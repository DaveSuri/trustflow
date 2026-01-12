from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from sqlalchemy import func
from app.core.database import get_db
from app.core.dependencies import require_role
from app.models.user import User, UserRole
from app.models.deal import Deal
from app.models.dispute import Dispute, DisputeStatus
from app.models.payment import Payment, PaymentStatus
from app.schemas.deal import DealResponse
from app.schemas.dispute import DisputeResponse
from app.schemas.payment import PaymentResponse

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/deals", response_model=List[DealResponse])
async def list_all_deals(
    current_user: User = Depends(require_role([UserRole.ADMIN.value])),
    db: Session = Depends(get_db)
):
    """List all deals (Admin only)"""
    deals = db.query(Deal).order_by(Deal.created_at.desc()).all()
    return deals


@router.get("/disputes", response_model=List[DisputeResponse])
async def list_all_disputes(
    current_user: User = Depends(require_role([UserRole.ADMIN.value])),
    db: Session = Depends(get_db)
):
    """List all disputes (Admin only)"""
    disputes = db.query(Dispute).order_by(Dispute.created_at.desc()).all()
    return disputes


@router.get("/payments", response_model=List[PaymentResponse])
async def list_all_payments(
    current_user: User = Depends(require_role([UserRole.ADMIN.value])),
    db: Session = Depends(get_db)
):
    """List all payments (Admin only)"""
    payments = db.query(Payment).order_by(Payment.created_at.desc()).all()
    return payments


@router.get("/analytics")
async def get_analytics(
    current_user: User = Depends(require_role([UserRole.ADMIN.value])),
    db: Session = Depends(get_db)
):
    """Get analytics dashboard data (Admin only)"""
    total_deals = db.query(func.count(Deal.id)).scalar() or 0
    
    active_disputes = db.query(func.count(Dispute.id)).filter(
        Dispute.status.in_([DisputeStatus.ARBITRATION, DisputeStatus.EVIDENCE_WINDOW, DisputeStatus.EVIDENCE_LOCKED])
    ).scalar() or 0
    
    total_payments = db.query(func.count(Payment.id)).filter(
        Payment.status == PaymentStatus.COMPLETED
    ).scalar() or 0
    
    total_amount_result = db.query(func.sum(Payment.amount)).filter(
        Payment.status == PaymentStatus.COMPLETED
    ).scalar()
    total_amount = float(total_amount_result) if total_amount_result else 0.0
    
    return {
        "total_deals": total_deals,
        "active_disputes": active_disputes,
        "total_payments": total_payments,
        "total_amount": total_amount
    }
