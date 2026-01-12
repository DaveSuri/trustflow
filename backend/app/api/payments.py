from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User, UserRole
from app.schemas.payment import PaymentResponse, PaymentWebhook
from app.services.payment_service import payment_service

router = APIRouter(prefix="/payments", tags=["payments"])


@router.post("/deals/{deal_id}/fund", response_model=PaymentResponse)
async def fund_deal(
    deal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Initiate payment for a deal"""
    try:
        payment = payment_service.initiate_payment(
            db=db,
            deal_id=deal_id,
            client_phone=current_user.phone
        )
        return payment
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/webhook", status_code=status.HTTP_200_OK)
async def payment_webhook(
    webhook_data: PaymentWebhook,
    db: Session = Depends(get_db)
):
    """Webhook endpoint for bank payment notifications"""
    try:
        payment = payment_service.confirm_payment(
            db=db,
            transaction_id=webhook_data.transaction_id,
            bank_reference=webhook_data.bank_reference
        )
        return {"status": "ok", "payment_id": payment.id}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{payment_id}", response_model=PaymentResponse)
async def get_payment(
    payment_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get payment details"""
    from app.models.payment import Payment
    payment = db.query(Payment).filter(Payment.id == payment_id).first()
    if not payment:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Payment not found")
    return payment


@router.post("/deals/{deal_id}/refund", response_model=PaymentResponse)
async def refund_deal(
    deal_id: int,
    amount: float,
    reason: str,
    current_user: User = Depends(require_role([UserRole.ADMIN.value, UserRole.ARBITRATOR.value])),
    db: Session = Depends(get_db)
):
    """Process refund for a deal (Admin/Arbitrator only)"""
    from decimal import Decimal
    try:
        payment = payment_service.process_refund(
            db=db,
            deal_id=deal_id,
            amount=Decimal(str(amount)),
            reason=reason
        )
        return payment
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
