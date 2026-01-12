from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.models.user import User, UserRole
from app.schemas.arbitration import ArbitrationResponse, ArbitrationDecision
from app.schemas.dispute import DisputeResponse
from app.services.arbitration_service import arbitration_service

router = APIRouter(prefix="/arbitrations", tags=["arbitrations"])


@router.get("/queue", response_model=List[DisputeResponse])
async def get_dispute_queue(
    current_user: User = Depends(require_role([UserRole.ARBITRATOR.value])),
    db: Session = Depends(get_db)
):
    """Get queue of disputes awaiting arbitration (Arbitrator only)"""
    disputes = arbitration_service.get_dispute_queue(db, current_user.id)
    return disputes


@router.post("/{dispute_id}/assign", response_model=DisputeResponse)
async def assign_arbitrator(
    dispute_id: int,
    arbitrator_id: int,
    current_user: User = Depends(require_role([UserRole.ADMIN.value])),
    db: Session = Depends(get_db)
):
    """Assign arbitrator to dispute (Admin only)"""
    try:
        dispute = arbitration_service.assign_arbitrator(
            db=db,
            dispute_id=dispute_id,
            arbitrator_id=arbitrator_id
        )
        return dispute
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{dispute_id}/decide", response_model=ArbitrationResponse, status_code=status.HTTP_201_CREATED)
async def issue_decision(
    dispute_id: int,
    decision_data: ArbitrationDecision,
    current_user: User = Depends(require_role([UserRole.ARBITRATOR.value])),
    db: Session = Depends(get_db)
):
    """Issue arbitration decision (Arbitrator only)"""
    try:
        arbitration = arbitration_service.issue_decision(
            db=db,
            dispute_id=dispute_id,
            arbitrator_id=current_user.id,
            decision_type=decision_data.decision_type,
            decision_amount=decision_data.decision_amount,
            reason=decision_data.reason
        )
        return arbitration
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{arbitration_id}", response_model=ArbitrationResponse)
async def get_arbitration(
    arbitration_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get arbitration details"""
    from app.models.arbitration import Arbitration
    arbitration = db.query(Arbitration).filter(Arbitration.id == arbitration_id).first()
    if not arbitration:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Arbitration not found")
    return arbitration
