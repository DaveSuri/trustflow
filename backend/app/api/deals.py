from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User, UserRole
from app.schemas.deal import DealCreate, DealResponse
from app.services.deal_service import deal_service

router = APIRouter(prefix="/deals", tags=["deals"])


@router.post("", response_model=DealResponse, status_code=status.HTTP_201_CREATED)
async def create_deal(
    deal_data: DealCreate,
    current_user: User = Depends(require_role([UserRole.CLIENT.value])),
    db: Session = Depends(get_db)
):
    """Create a new deal (Client only)"""
    try:
        milestones_data = [m.dict() for m in deal_data.milestones]
        deal = deal_service.create_deal(
            db=db,
            client_id=current_user.id,
            provider_email=deal_data.provider_email,
            total_amount=deal_data.total_amount,
            terms=deal_data.terms,
            auto_approval_hours=deal_data.auto_approval_hours,
            milestones_data=milestones_data
        )
        return deal
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("", response_model=List[DealResponse])
async def list_deals(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List deals for current user"""
    deals = deal_service.list_deals(db, current_user.id, current_user.role.value)
    return deals


@router.get("/{deal_id}", response_model=DealResponse)
async def get_deal(
    deal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get deal details"""
    deal = deal_service.get_deal(db, deal_id, current_user.id)
    if not deal:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Deal not found")
    return deal


@router.post("/{deal_id}/accept", response_model=DealResponse)
async def accept_deal(
    deal_id: int,
    current_user: User = Depends(require_role([UserRole.PROVIDER.value])),
    db: Session = Depends(get_db)
):
    """Accept a deal (Provider only)"""
    try:
        deal = deal_service.accept_deal(db, deal_id, current_user.id)
        return deal
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
