from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.dispute import DisputeCreate, DisputeResponse, EvidenceCreate, EvidenceResponse
from app.services.dispute_service import dispute_service

router = APIRouter(prefix="/disputes", tags=["disputes"])


@router.post("/deals/{deal_id}/milestones/{milestone_id}/disputes", response_model=DisputeResponse, status_code=status.HTTP_201_CREATED)
async def create_dispute(
    deal_id: int,
    milestone_id: int,
    dispute_data: DisputeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Raise a dispute for a milestone"""
    try:
        dispute = dispute_service.create_dispute(
            db=db,
            deal_id=deal_id,
            raised_by_id=current_user.id,
            reason_code=dispute_data.reason_code,
            description=dispute_data.description,
            milestone_id=milestone_id
        )
        return dispute
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{dispute_id}/disputes", response_model=DisputeResponse, status_code=status.HTTP_201_CREATED)
async def create_deal_dispute(
    dispute_id: int,  # This is actually deal_id, but keeping route structure
    dispute_data: DisputeCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Raise a dispute for a deal"""
    try:
        dispute = dispute_service.create_dispute(
            db=db,
            deal_id=dispute_id,
            raised_by_id=current_user.id,
            reason_code=dispute_data.reason_code,
            description=dispute_data.description,
            milestone_id=dispute_data.milestone_id
        )
        return dispute
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{dispute_id}", response_model=DisputeResponse)
async def get_dispute(
    dispute_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get dispute details"""
    from app.models.dispute import Dispute
    dispute = db.query(Dispute).filter(Dispute.id == dispute_id).first()
    if not dispute:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Dispute not found")
    return dispute


@router.post("/{dispute_id}/evidence", response_model=EvidenceResponse, status_code=status.HTTP_201_CREATED)
async def submit_evidence(
    dispute_id: int,
    evidence_type: str = Form(...),
    url: Optional[str] = Form(None),
    file: Optional[UploadFile] = File(None),
    content: Optional[str] = Form(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Submit evidence for a dispute"""
    try:
        file_content = None
        if file:
            file_content = await file.read()
        
        evidence = dispute_service.submit_evidence(
            db=db,
            dispute_id=dispute_id,
            uploaded_by_id=current_user.id,
            evidence_type=evidence_type,
            url=url,
            file_content=file_content,
            content=content
        )
        return evidence
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get("/{dispute_id}/evidence", response_model=List[EvidenceResponse])
async def list_evidence(
    dispute_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all evidence for a dispute"""
    evidence = dispute_service.list_evidence(db, dispute_id)
    return evidence


@router.put("/{dispute_id}/evidence/lock", response_model=DisputeResponse)
async def lock_evidence(
    dispute_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Lock evidence window and anchor on blockchain"""
    try:
        dispute = dispute_service.lock_evidence(db, dispute_id)
        return dispute
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
