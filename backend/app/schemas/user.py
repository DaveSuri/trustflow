from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime
from app.models.user import UserRole


class UserBase(BaseModel):
    email: EmailStr
    phone: str
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str
    role: UserRole = UserRole.CLIENT


class UserResponse(UserBase):
    id: int
    role: UserRole
    kyc_status: str
    created_at: datetime

    class Config:
        from_attributes = True


class OTPLoginRequest(BaseModel):
    access_token: str  # JWT token from MSG91 widget


class OTPRegisterRequest(BaseModel):
    access_token: str  # JWT token from MSG91 widget
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: UserRole = UserRole.CLIENT


class Token(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse
