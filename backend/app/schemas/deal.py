from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime
from decimal import Decimal
from app.models.deal import DealStatus


class MilestoneCreate(BaseModel):
    amount: Decimal
    description: str
    deadline: Optional[datetime] = None


class DealCreate(BaseModel):
    provider_email: EmailStr
    total_amount: Decimal
    terms: Optional[str] = None
    auto_approval_hours: int = 72
    milestones: List[MilestoneCreate]


class DealResponse(BaseModel):
    id: int
    client_id: int
    provider_id: Optional[int]
    total_amount: Decimal
    status: DealStatus
    terms: Optional[str]
    auto_approval_hours: int
    created_at: datetime
    accepted_at: Optional[datetime]
    funded_at: Optional[datetime]
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True
