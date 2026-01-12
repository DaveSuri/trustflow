from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
from app.core.database import get_db
from app.core.security import create_access_token
from app.core.dependencies import get_current_user
from app.core.config import settings
from app.models.user import User, UserRole
from app.schemas.user import UserResponse, Token
from app.integrations.otp import otp_service

router = APIRouter(prefix="/auth", tags=["auth"])


class OTPLoginRequest(BaseModel):
    access_token: str  # JWT token from MSG91 widget


class OTPRegisterRequest(BaseModel):
    access_token: str  # JWT token from MSG91 widget
    email: Optional[EmailStr] = None
    full_name: Optional[str] = None
    role: UserRole = UserRole.CLIENT


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
async def register(user_data: OTPRegisterRequest, db: Session = Depends(get_db)):
    """Register a new user with OTP verification"""
    # Verify OTP token
    try:
        verification = otp_service.verify_token(user_data.access_token)
        if not verification.get("verified"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="OTP verification failed"
            )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    
    # Get phone/email from verification
    phone = verification.get("phone")
    email = user_data.email or verification.get("email")
    
    if not phone and not email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Phone or email required"
        )
    
    # Check if user exists
    query = db.query(User)
    if phone:
        query = query.filter(User.phone == phone)
    if email:
        query = query.filter(User.email == email)
    
    existing_user = query.first()
    
    if existing_user:
        # User exists, login instead
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": existing_user.id}, expires_delta=access_token_expires
        )
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": existing_user
        }
    
    # Create new user (no password needed for OTP auth)
    db_user = User(
        email=email,
        phone=phone,
        full_name=user_data.full_name,
        hashed_password="",  # No password for OTP auth
        role=user_data.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    # Generate JWT token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": db_user.id}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": db_user
    }


@router.post("/login", response_model=Token)
async def login(
    login_data: OTPLoginRequest,
    db: Session = Depends(get_db)
):
    """Login with OTP verification"""
    # Verify OTP token
    try:
        verification = otp_service.verify_token(login_data.access_token)
        if not verification.get("verified"):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="OTP verification failed"
            )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    
    # Find user by phone or email
    phone = verification.get("phone")
    email = verification.get("email")
    
    user = None
    if phone:
        user = db.query(User).filter(User.phone == phone).first()
    if not user and email:
        user = db.query(User).filter(User.email == email).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found. Please register first.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Generate JWT token
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user
