from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
from app.models.payment import PaymentStatus


class PaymentResponse(BaseModel):
    id: int
    deal_id: int
    amount: Decimal
    upi_transaction_id: Optional[str]
    status: PaymentStatus
    bank_reference: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class PaymentWebhook(BaseModel):
    transaction_id: str
    status: str
    bank_reference: str
    amount: Decimal
    timestamp: datetime
