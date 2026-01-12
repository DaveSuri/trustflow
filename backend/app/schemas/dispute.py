from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from app.models.dispute import DisputeReason, DisputeStatus


class DisputeCreate(BaseModel):
    milestone_id: Optional[int] = None
    reason_code: DisputeReason
    description: Optional[str] = None


class EvidenceCreate(BaseModel):
    evidence_type: str  # file, url, chat_log, hash, timestamp_proof
    url: Optional[str] = None
    content: Optional[str] = None  # For chat logs or other text content


class EvidenceResponse(BaseModel):
    id: int
    dispute_id: int
    uploaded_by_id: int
    evidence_type: str
    file_hash: Optional[str]
    url: Optional[str]
    content_hash: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class DisputeResponse(BaseModel):
    id: int
    deal_id: int
    milestone_id: Optional[int]
    raised_by_id: int
    reason_code: DisputeReason
    description: Optional[str]
    status: DisputeStatus
    evidence_window_closes_at: Optional[datetime]
    evidence_locked_at: Optional[datetime]
    created_at: datetime
    resolved_at: Optional[datetime]

    class Config:
        from_attributes = True
