from typing import Optional
from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import datetime, timedelta
from app.models.milestone import Milestone, MilestoneStatus
from app.models.deal import Deal, DealStatus
from app.services.payment_service import payment_service
import logging

logger = logging.getLogger(__name__)


class MilestoneService:
    """Service for milestone management"""
    
    @staticmethod
    def submit_milestone(
        db: Session,
        deal_id: int,
        milestone_id: int,
        provider_id: int,
        description: Optional[str] = None
    ) -> Milestone:
        """Submit a milestone for approval"""
        milestone = db.query(Milestone).filter(
            Milestone.id == milestone_id,
            Milestone.deal_id == deal_id
        ).first()
        
        if not milestone:
            raise ValueError("Milestone not found")
        
        deal = db.query(Deal).filter(Deal.id == deal_id).first()
        if not deal or deal.provider_id != provider_id:
            raise ValueError("Unauthorized or deal not found")
        
        if milestone.status != MilestoneStatus.PENDING:
            raise ValueError(f"Milestone cannot be submitted in status: {milestone.status}")
        
        milestone.status = MilestoneStatus.SUBMITTED
        milestone.submitted_at = datetime.utcnow()
        if description:
            milestone.description = f"{milestone.description}\n\nSubmission notes: {description}"
        
        db.commit()
        db.refresh(milestone)
        
        return milestone
    
    @staticmethod
    def approve_milestone(
        db: Session,
        deal_id: int,
        milestone_id: int,
        client_id: int
    ) -> Milestone:
        """Approve a milestone and release payment"""
        milestone = db.query(Milestone).filter(
            Milestone.id == milestone_id,
            Milestone.deal_id == deal_id
        ).first()
        
        if not milestone:
            raise ValueError("Milestone not found")
        
        deal = db.query(Deal).filter(Deal.id == deal_id).first()
        if not deal or deal.client_id != client_id:
            raise ValueError("Unauthorized or deal not found")
        
        if milestone.status != MilestoneStatus.SUBMITTED:
            raise ValueError(f"Milestone cannot be approved in status: {milestone.status}")
        
        milestone.status = MilestoneStatus.APPROVED
        milestone.approved_at = datetime.utcnow()
        db.commit()
        
        # Release payment
        try:
            # Get provider account from deal
            from app.models.user import User
            provider = db.query(User).filter(User.id == deal.provider_id).first()
            if provider:
                payment_service.release_funds(
                    db=db,
                    deal_id=deal_id,
                    amount=milestone.amount,
                    provider_account=provider.phone  # Using phone as account identifier
                )
                milestone.status = MilestoneStatus.RELEASED
                milestone.released_at = datetime.utcnow()
                db.commit()
        except Exception as e:
            logger.error(f"Failed to release funds for milestone: {e}")
            # Don't fail the approval, but log the error
        
        db.refresh(milestone)
        return milestone
    
    @staticmethod
    def auto_approve_milestone(
        db: Session,
        deal_id: int,
        milestone_id: int
    ) -> Optional[Milestone]:
        """Auto-approve milestone after auto-approval window"""
        milestone = db.query(Milestone).filter(
            Milestone.id == milestone_id,
            Milestone.deal_id == deal_id
        ).first()
        
        if not milestone:
            return None
        
        if milestone.status != MilestoneStatus.SUBMITTED:
            return None
        
        deal = db.query(Deal).filter(Deal.id == deal_id).first()
        if not deal:
            return None
        
        # Check if auto-approval window has passed
        if milestone.submitted_at:
            auto_approval_time = milestone.submitted_at + timedelta(hours=deal.auto_approval_hours)
            if datetime.utcnow() >= auto_approval_time:
                return MilestoneService.approve_milestone(
                    db=db,
                    deal_id=deal_id,
                    milestone_id=milestone_id,
                    client_id=deal.client_id
                )
        
        return None
    
    @staticmethod
    def list_milestones(db: Session, deal_id: int) -> list[Milestone]:
        """List all milestones for a deal"""
        return db.query(Milestone).filter(
            Milestone.deal_id == deal_id
        ).order_by(Milestone.sequence).all()


milestone_service = MilestoneService()
