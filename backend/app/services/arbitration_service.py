from typing import Optional, List
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from decimal import Decimal
from app.models.arbitration import Arbitration, DecisionType
from app.models.dispute import Dispute, DisputeStatus
from app.models.user import User, UserRole
from app.services.payment_service import payment_service
from app.blockchain.arbitration_contract import arbitration_contract
import json
import logging

logger = logging.getLogger(__name__)


class ArbitrationService:
    """Service for arbitration management"""
    
    DECISION_SLA_DAYS = 5
    
    @staticmethod
    def assign_arbitrator(
        db: Session,
        dispute_id: int,
        arbitrator_id: int
    ) -> Dispute:
        """Assign an arbitrator to a dispute"""
        dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
        if not dispute:
            raise ValueError("Dispute not found")
        
        if dispute.status != DisputeStatus.EVIDENCE_LOCKED:
            raise ValueError(f"Dispute must be in EVIDENCE_LOCKED status. Current: {dispute.status}")
        
        arbitrator = db.query(User).filter(
            User.id == arbitrator_id,
            User.role == UserRole.ARBITRATOR
        ).first()
        
        if not arbitrator:
            raise ValueError("Invalid arbitrator")
        
        dispute.status = DisputeStatus.ARBITRATION
        db.commit()
        db.refresh(dispute)
        
        return dispute
    
    @staticmethod
    def get_dispute_queue(db: Session, arbitrator_id: Optional[int] = None) -> List[Dispute]:
        """Get queue of disputes awaiting arbitration"""
        query = db.query(Dispute).filter(
            Dispute.status == DisputeStatus.ARBITRATION
        )
        
        if arbitrator_id:
            # Get disputes assigned to specific arbitrator
            from app.models.arbitration import Arbitration
            query = query.join(Arbitration).filter(Arbitration.arbitrator_id == arbitrator_id)
        
        return query.order_by(Dispute.evidence_locked_at).all()
    
    @staticmethod
    def issue_decision(
        db: Session,
        dispute_id: int,
        arbitrator_id: int,
        decision_type: DecisionType,
        decision_amount: Optional[Decimal],
        reason: str
    ) -> Arbitration:
        """Issue arbitration decision and execute"""
        dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
        if not dispute:
            raise ValueError("Dispute not found")
        
        if dispute.status != DisputeStatus.ARBITRATION:
            raise ValueError(f"Dispute must be in ARBITRATION status. Current: {dispute.status}")
        
        # Check if decision already exists
        existing = db.query(Arbitration).filter(Arbitration.dispute_id == dispute_id).first()
        if existing:
            raise ValueError("Decision already issued for this dispute")
        
        # Create arbitration decision
        arbitration = Arbitration(
            dispute_id=dispute_id,
            arbitrator_id=arbitrator_id,
            decision_type=decision_type,
            decision_amount=decision_amount,
            reason=reason
        )
        db.add(arbitration)
        db.flush()
        
        # Log on blockchain
        try:
            decision_data = {
                "dispute_id": dispute_id,
                "decision_type": decision_type.value,
                "decision_amount": str(decision_amount) if decision_amount else None,
                "reason": reason,
                "arbitrator_id": arbitrator_id
            }
            tx_hash = arbitration_contract.log_decision(dispute_id, decision_data)
            if tx_hash:
                arbitration.blockchain_tx_hash = tx_hash
        except Exception as e:
            logger.warning(f"Failed to log decision on blockchain: {e}")
        
        # Execute decision
        try:
            ArbitrationService._execute_decision(
                db=db,
                dispute=dispute,
                decision_type=decision_type,
                decision_amount=decision_amount
            )
            arbitration.executed_at = datetime.utcnow()
        except Exception as e:
            logger.error(f"Failed to execute decision: {e}")
            # Don't fail, but log error
        
        # Update dispute status
        dispute.status = DisputeStatus.RESOLVED
        dispute.resolved_at = datetime.utcnow()
        db.commit()
        db.refresh(arbitration)
        
        return arbitration
    
    @staticmethod
    def _execute_decision(
        db: Session,
        dispute: Dispute,
        decision_type: DecisionType,
        decision_amount: Optional[Decimal]
    ):
        """Execute arbitration decision by releasing/refunding funds"""
        from app.models.deal import Deal
        deal = db.query(Deal).filter(Deal.id == dispute.deal_id).first()
        if not deal:
            return
        
        if decision_type == DecisionType.FULL_RELEASE:
            # Release full amount to provider
            from app.models.user import User
            provider = db.query(User).filter(User.id == deal.provider_id).first()
            if provider:
                payment_service.release_funds(
                    db=db,
                    deal_id=deal.id,
                    amount=deal.total_amount,
                    provider_account=provider.phone
                )
        elif decision_type == DecisionType.PARTIAL_RELEASE and decision_amount:
            # Release partial amount
            from app.models.user import User
            provider = db.query(User).filter(User.id == deal.provider_id).first()
            if provider:
                payment_service.release_funds(
                    db=db,
                    deal_id=deal.id,
                    amount=decision_amount,
                    provider_account=provider.phone
                )
            # Refund remainder
            refund_amount = deal.total_amount - decision_amount
            if refund_amount > 0:
                payment_service.process_refund(
                    db=db,
                    deal_id=deal.id,
                    amount=refund_amount,
                    reason="Partial refund per arbitration decision"
                )
        elif decision_type == DecisionType.FULL_REFUND:
            # Refund full amount to client
            payment_service.process_refund(
                db=db,
                deal_id=deal.id,
                amount=deal.total_amount,
                reason="Full refund per arbitration decision"
            )


arbitration_service = ArbitrationService()
