from sqlalchemy import Column, Integer, String, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.core.database import Base


class UserRole(str, enum.Enum):
    CLIENT = "client"
    PROVIDER = "provider"
    ARBITRATOR = "arbitrator"
    ADMIN = "admin"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=True)
    phone = Column(String, unique=True, index=True, nullable=True)
    hashed_password = Column(String, nullable=True)  # Optional for OTP auth
    role = Column(SQLEnum(UserRole), nullable=False, default=UserRole.CLIENT)
    kyc_status = Column(String, default="pending")  # pending, verified, rejected
    full_name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    deals_as_client = relationship("Deal", foreign_keys="Deal.client_id", back_populates="client")
    deals_as_provider = relationship("Deal", foreign_keys="Deal.provider_id", back_populates="provider")
    arbitrations = relationship("Arbitration", back_populates="arbitrator")
