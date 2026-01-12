from typing import Optional, List
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from app.models.dispute import Dispute, DisputeStatus, DisputeReason
from app.models.evidence import Evidence, EvidenceType
from app.models.deal import Deal, DealStatus
from app.models.milestone import Milestone, MilestoneStatus
from app.integrations.storage import storage_service
from app.blockchain.evidence_contract import evidence_contract
import logging

logger = logging.getLogger(__name__)


class DisputeService:
    """Service for dispute management"""
    
    EVIDENCE_WINDOW_HOURS = 72
    
    @staticmethod
    def create_dispute(
        db: Session,
        deal_id: int,
        raised_by_id: int,
        reason_code: DisputeReason,
        description: Optional[str],
        milestone_id: Optional[int] = None
    ) -> Dispute:
        """Create a new dispute"""
        deal = db.query(Deal).filter(Deal.id == deal_id).first()
        if not deal:
            raise ValueError("Deal not found")
        
        # Verify user is part of the deal
        if deal.client_id != raised_by_id and deal.provider_id != raised_by_id:
            raise ValueError("Unauthorized: User not part of this deal")
        
        if milestone_id:
            milestone = db.query(Milestone).filter(
                Milestone.id == milestone_id,
                Milestone.deal_id == deal_id
            ).first()
            if not milestone:
                raise ValueError("Milestone not found")
        
        # Create dispute
        evidence_window_closes_at = datetime.utcnow() + timedelta(hours=DisputeService.EVIDENCE_WINDOW_HOURS)
        
        dispute = Dispute(
            deal_id=deal_id,
            milestone_id=milestone_id,
            raised_by_id=raised_by_id,
            reason_code=reason_code,
            description=description,
            status=DisputeStatus.RAISED,
            evidence_window_closes_at=evidence_window_closes_at
        )
        db.add(dispute)
        db.flush()
        
        # Update deal status
        deal.status = DealStatus.DISPUTED
        db.commit()
        
        # Update milestone status if applicable
        if milestone_id:
            milestone.status = MilestoneStatus.DISPUTED
            db.commit()
        
        db.refresh(dispute)
        
        # Transition to evidence window
        dispute.status = DisputeStatus.EVIDENCE_WINDOW
        db.commit()
        
        return dispute
    
    @staticmethod
    def submit_evidence(
        db: Session,
        dispute_id: int,
        uploaded_by_id: int,
        evidence_type: str,
        url: Optional[str] = None,
        file_content: Optional[bytes] = None,
        content: Optional[str] = None
    ) -> Evidence:
        """Submit evidence for a dispute"""
        dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
        if not dispute:
            raise ValueError("Dispute not found")
        
        # Verify evidence window is still open
        if dispute.status != DisputeStatus.EVIDENCE_WINDOW:
            raise ValueError(f"Evidence cannot be submitted. Current status: {dispute.status}")
        
        if dispute.evidence_window_closes_at and datetime.utcnow() > dispute.evidence_window_closes_at:
            raise ValueError("Evidence window has closed")
        
        # Verify user is part of the deal
        deal = db.query(Deal).filter(Deal.id == dispute.deal_id).first()
        if not deal or (deal.client_id != uploaded_by_id and deal.provider_id != uploaded_by_id):
            raise ValueError("Unauthorized: User not part of this deal")
        
        # Process evidence based on type
        file_hash = None
        content_hash = None
        
        if evidence_type == EvidenceType.FILE.value and file_content:
            upload_result = storage_service.upload_file(
                file_content=file_content,
                filename=f"evidence_{dispute_id}_{uploaded_by_id}_{datetime.utcnow().timestamp()}.bin",
                dispute_id=dispute_id
            )
            file_hash = upload_result["file_hash"]
            url = upload_result["url"]
        elif evidence_type == EvidenceType.URL.value and url:
            # Just use the URL
            pass
        elif evidence_type == EvidenceType.CHAT_LOG.value and content:
            content_hash = storage_service.compute_hash(content.encode())
        
        # Create evidence record
        evidence = Evidence(
            dispute_id=dispute_id,
            uploaded_by_id=uploaded_by_id,
            evidence_type=evidence_type,
            file_hash=file_hash,
            url=url,
            content_hash=content_hash
        )
        db.add(evidence)
        db.commit()
        db.refresh(evidence)
        
        return evidence
    
    @staticmethod
    def lock_evidence(db: Session, dispute_id: int) -> Dispute:
        """Lock evidence window and generate Merkle root"""
        dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
        if not dispute:
            raise ValueError("Dispute not found")
        
        if dispute.status != DisputeStatus.EVIDENCE_WINDOW:
            raise ValueError(f"Evidence cannot be locked. Current status: {dispute.status}")
        
        # Get all evidence
        evidence_list = db.query(Evidence).filter(Evidence.dispute_id == dispute_id).all()
        
        # Generate Merkle root from evidence hashes
        hashes = []
        for ev in evidence_list:
            if ev.file_hash:
                hashes.append(ev.file_hash)
            elif ev.content_hash:
                hashes.append(ev.content_hash)
        
        if hashes:
            merkle_root = storage_service.generate_merkle_root(hashes)
            merkle_root_bytes = bytes.fromhex(merkle_root)
            
            # Anchor on blockchain
            try:
                tx_hash = evidence_contract.anchor_evidence(dispute_id, merkle_root_bytes)
                logger.info(f"Evidence anchored on blockchain: {tx_hash}")
            except Exception as e:
                logger.warning(f"Failed to anchor evidence on blockchain: {e}")
        
        # Lock evidence
        dispute.status = DisputeStatus.EVIDENCE_LOCKED
        dispute.evidence_locked_at = datetime.utcnow()
        db.commit()
        db.refresh(dispute)
        
        return dispute
    
    @staticmethod
    def list_evidence(db: Session, dispute_id: int) -> List[Evidence]:
        """List all evidence for a dispute"""
        return db.query(Evidence).filter(Evidence.dispute_id == dispute_id).all()


dispute_service = DisputeService()
