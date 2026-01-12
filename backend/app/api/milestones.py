from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User, UserRole
from app.schemas.milestone import MilestoneResponse, MilestoneSubmit, MilestoneApprove
from app.services.milestone_service import milestone_service

router = APIRouter(tags=["milestones"])


@router.get("/deals/{deal_id}/milestones", response_model=List[MilestoneResponse])
async def list_milestones(
    deal_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all milestones for a deal"""
    milestones = milestone_service.list_milestones(db, deal_id)
    return milestones


@router.post("/deals/{deal_id}/milestones/{milestone_id}/submit", response_model=MilestoneResponse)
async def submit_milestone(
    deal_id: int,
    milestone_id: int,
    submit_data: MilestoneSubmit,
    current_user: User = Depends(require_role([UserRole.PROVIDER.value])),
    db: Session = Depends(get_db)
):
    """Submit a milestone for approval (Provider only)"""
    try:
        milestone = milestone_service.submit_milestone(
            db=db,
            deal_id=deal_id,
            milestone_id=milestone_id,
            provider_id=current_user.id,
            description=submit_data.description
        )
        return milestone
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/deals/{deal_id}/milestones/{milestone_id}/approve", response_model=MilestoneResponse)
async def approve_milestone(
    deal_id: int,
    milestone_id: int,
    approve_data: MilestoneApprove,
    current_user: User = Depends(require_role([UserRole.CLIENT.value])),
    db: Session = Depends(get_db)
):
    """Approve a milestone and release payment (Client only)"""
    try:
        milestone = milestone_service.approve_milestone(
            db=db,
            deal_id=deal_id,
            milestone_id=milestone_id,
            client_id=current_user.id
        )
        return milestone
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
