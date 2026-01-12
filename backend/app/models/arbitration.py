from sqlalchemy import Column, Integer, String, Numeric, DateTime, Enum as SQLEnum, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class DecisionType(str, enum.Enum):
    FULL_RELEASE = "full_release"
    PARTIAL_RELEASE = "partial_release"
    FULL_REFUND = "full_refund"


class Arbitration(Base):
    __tablename__ = "arbitrations"

    id = Column(Integer, primary_key=True, index=True)
    dispute_id = Column(Integer, ForeignKey("disputes.id"), unique=True, nullable=False)
    arbitrator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    decision_type = Column(SQLEnum(DecisionType), nullable=False)
    decision_amount = Column(Numeric(15, 2), nullable=True)
    reason = Column(Text, nullable=False)
    blockchain_tx_hash = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    executed_at = Column(DateTime(timezone=True), nullable=True)

    # Relationships
    dispute = relationship("Dispute", back_populates="arbitration")
    arbitrator = relationship("User", back_populates="arbitrations")
