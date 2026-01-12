from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from decimal import Decimal
from app.models.milestone import MilestoneStatus


class MilestoneResponse(BaseModel):
    id: int
    deal_id: int
    amount: Decimal
    description: str
    deadline: Optional[datetime]
    status: MilestoneStatus
    sequence: int
    submitted_at: Optional[datetime]
    approved_at: Optional[datetime]
    released_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class MilestoneSubmit(BaseModel):
    description: Optional[str] = None  # Additional notes


class MilestoneApprove(BaseModel):
    notes: Optional[str] = None
