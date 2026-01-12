from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class DisputeReason(str, enum.Enum):
    NON_DELIVERY = "non_delivery"
    PARTIAL_DELIVERY = "partial_delivery"
    QUALITY_MISMATCH = "quality_mismatch"
    DEADLINE_BREACH = "deadline_breach"
    SCOPE_AMBIGUITY = "scope_ambiguity"
    OTHER = "other"


class DisputeStatus(str, enum.Enum):
    RAISED = "raised"
    EVIDENCE_WINDOW = "evidence_window"
    EVIDENCE_LOCKED = "evidence_locked"
    ARBITRATION = "arbitration"
    RESOLVED = "resolved"
    CANCELLED = "cancelled"


class Dispute(Base):
    __tablename__ = "disputes"

    id = Column(Integer, primary_key=True, index=True)
    deal_id = Column(Integer, ForeignKey("deals.id"), nullable=False)
    milestone_id = Column(Integer, ForeignKey("milestones.id"), nullable=True)
    raised_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    reason_code = Column(SQLEnum(DisputeReason), nullable=False)
    description = Column(Text, nullable=True)
    status = Column(SQLEnum(DisputeStatus), nullable=False, default=DisputeStatus.RAISED)
    evidence_window_closes_at = Column(DateTime(timezone=True), nullable=True)
    evidence_locked_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    resolved_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    deal = relationship("Deal", back_populates="disputes")
    milestone = relationship("Milestone", back_populates="disputes")
    raised_by = relationship("User")
    evidence = relationship("Evidence", back_populates="dispute", cascade="all, delete-orphan")
    arbitration = relationship("Arbitration", back_populates="dispute", uselist=False)
