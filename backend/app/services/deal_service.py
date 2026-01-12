from typing import Optional
from sqlalchemy.orm import Session
from decimal import Decimal
from app.models.deal import Deal, DealStatus
from app.models.user import User
from app.models.milestone import Milestone, MilestoneStatus
from app.models.deal_state import DealState
from app.blockchain.deal_contract import deal_contract
import json
import logging

logger = logging.getLogger(__name__)


class DealService:
    """Service for deal management"""
    
    @staticmethod
    def create_deal(
        db: Session,
        client_id: int,
        provider_email: str,
        total_amount: Decimal,
        terms: Optional[str],
        auto_approval_hours: int,
        milestones_data: list
    ) -> Deal:
        """Create a new deal"""
        # Find provider by email
        provider = db.query(User).filter(User.email == provider_email).first()
        if not provider:
            raise ValueError(f"Provider with email {provider_email} not found")
        
        # Validate milestone amounts sum to total
        milestone_total = sum(Decimal(str(m["amount"])) for m in milestones_data)
        if milestone_total != total_amount:
            raise ValueError("Milestone amounts must sum to total amount")
        
        # Create deal
        deal = Deal(
            client_id=client_id,
            provider_id=provider.id,
            total_amount=total_amount,
            status=DealStatus.PENDING_ACCEPTANCE,
            terms=terms,
            auto_approval_hours=auto_approval_hours
        )
        db.add(deal)
        db.flush()
        
        # Create milestones
        for idx, milestone_data in enumerate(milestones_data, start=1):
            milestone = Milestone(
                deal_id=deal.id,
                amount=Decimal(str(milestone_data["amount"])),
                description=milestone_data["description"],
                deadline=milestone_data.get("deadline"),
                sequence=idx,
                status=MilestoneStatus.PENDING
            )
            db.add(milestone)
        
        db.commit()
        db.refresh(deal)
        
        # Log on blockchain (graceful failure)
        try:
            state_snapshot = {
                "deal_id": deal.id,
                "status": deal.status.value,
                "total_amount": str(deal.total_amount),
                "created_at": deal.created_at.isoformat()
            }
            tx_hash = deal_contract.update_deal_state(deal.id, state_snapshot)
            if tx_hash:
                deal_state = DealState(
                    deal_id=deal.id,
                    blockchain_tx_hash=tx_hash,
                    state_snapshot=json.dumps(state_snapshot)
                )
                db.add(deal_state)
                db.commit()
        except Exception as e:
            logger.warning(f"Failed to log deal on blockchain: {e}")
        
        return deal
    
    @staticmethod
    def accept_deal(db: Session, deal_id: int, provider_id: int) -> Deal:
        """Accept a deal by provider"""
        deal = db.query(Deal).filter(Deal.id == deal_id).first()
        if not deal:
            raise ValueError("Deal not found")
        
        if deal.provider_id != provider_id:
            raise ValueError("Unauthorized: Not the provider for this deal")
        
        if deal.status != DealStatus.PENDING_ACCEPTANCE:
            raise ValueError(f"Deal cannot be accepted in status: {deal.status}")
        
        from datetime import datetime
        deal.status = DealStatus.ACCEPTED
        deal.accepted_at = datetime.utcnow()
        db.commit()
        db.refresh(deal)
        
        return deal
    
    @staticmethod
    def get_deal(db: Session, deal_id: int, user_id: int) -> Optional[Deal]:
        """Get a deal (only if user is client or provider)"""
        deal = db.query(Deal).filter(Deal.id == deal_id).first()
        if not deal:
            return None
        
        if deal.client_id != user_id and deal.provider_id != user_id:
            return None
        
        return deal
    
    @staticmethod
    def list_deals(db: Session, user_id: int, user_role: str) -> list[Deal]:
        """List deals for a user"""
        query = db.query(Deal)
        
        if user_role == "client":
            query = query.filter(Deal.client_id == user_id)
        elif user_role == "provider":
            query = query.filter(Deal.provider_id == user_id)
        # Admin and arbitrator can see all deals
        
        return query.order_by(Deal.created_at.desc()).all()


deal_service = DealService()
