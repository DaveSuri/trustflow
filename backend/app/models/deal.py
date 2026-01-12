from sqlalchemy import Column, Integer, String, Numeric, DateTime, Enum as SQLEnum, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class DealStatus(str, enum.Enum):
    DRAFT = "draft"
    PENDING_ACCEPTANCE = "pending_acceptance"
    ACCEPTED = "accepted"
    FUNDED = "funded"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    DISPUTED = "disputed"


class Deal(Base):
    __tablename__ = "deals"

    id = Column(Integer, primary_key=True, index=True)
    client_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    provider_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    total_amount = Column(Numeric(15, 2), nullable=False)
    status = Column(SQLEnum(DealStatus), nullable=False, default=DealStatus.DRAFT)
    terms = Column(Text, nullable=True)
    auto_approval_hours = Column(Integer, default=72)  # Hours for auto-approval
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    accepted_at = Column(DateTime(timezone=True), nullable=True)
    funded_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    
    # Additional metadata
    metadata = Column(JSON, nullable=True)

    # Relationships
    client = relationship("User", foreign_keys=[client_id], back_populates="deals_as_client")
    provider = relationship("User", foreign_keys=[provider_id], back_populates="deals_as_provider")
    milestones = relationship("Milestone", back_populates="deal", cascade="all, delete-orphan")
    payments = relationship("Payment", back_populates="deal", cascade="all, delete-orphan")
    disputes = relationship("Dispute", back_populates="deal", cascade="all, delete-orphan")
    states = relationship("DealState", back_populates="deal", cascade="all, delete-orphan")
