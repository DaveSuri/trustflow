from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
from app.models.arbitration import DecisionType


class ArbitrationResponse(BaseModel):
    id: int
    dispute_id: int
    arbitrator_id: int
    decision_type: DecisionType
    decision_amount: Optional[Decimal]
    reason: str
    blockchain_tx_hash: Optional[str]
    created_at: datetime
    executed_at: Optional[datetime]

    class Config:
        from_attributes = True


class ArbitrationDecision(BaseModel):
    decision_type: DecisionType
    decision_amount: Optional[Decimal] = None
    reason: str
