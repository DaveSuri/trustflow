from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class EvidenceType(str, enum.Enum):
    FILE = "file"
    URL = "url"
    CHAT_LOG = "chat_log"
    HASH = "hash"
    TIMESTAMP_PROOF = "timestamp_proof"


class Evidence(Base):
    __tablename__ = "evidence"

    id = Column(Integer, primary_key=True, index=True)
    dispute_id = Column(Integer, ForeignKey("disputes.id"), nullable=False)
    uploaded_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    evidence_type = Column(SQLEnum(EvidenceType), nullable=False)
    file_hash = Column(String, nullable=True)  # SHA-256 hash
    url = Column(String, nullable=True)
    content_hash = Column(String, nullable=True)  # Hash of content
    metadata = Column(Text, nullable=True)  # JSON string for additional data
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    dispute = relationship("Dispute", back_populates="evidence")
    uploaded_by = relationship("User")
