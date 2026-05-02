from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timezone
from typing import List, Any

from schema import VerificationCreateRequest, VerificationVerifyRequest, VerificationResponse
from model import Verification, User
from dependencies import get_db, get_current_user

router = APIRouter(prefix="/api/v1/users/me/verifications", tags=["User Verification"])

@router.post("/send", response_model=VerificationResponse)
def request_verification(
    request: VerificationCreateRequest, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
) -> Any:
    # In a real app, trigger an email/SMS or document parsing service here
    
    verification = Verification(
        ref_id=current_user.id,
        ref_type="USER",
        verification_type=request.verification_type,
        value=request.value,
        status="PENDING"
    )
    db.add(verification)
    db.commit()
    db.refresh(verification)
    return verification

@router.post("/{verification_id}/verify", response_model=VerificationResponse)
def verify_code_or_doc(
    verification_id: str,
    request: VerificationVerifyRequest, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
) -> Any:
    verification = db.query(Verification).filter(
        Verification.id == verification_id,
        Verification.ref_id == current_user.id
    ).first()

    if not verification or verification.status != "PENDING":
        raise HTTPException(status_code=400, detail="Invalid or expired verification request")

    # Mock logic: Assume the code provided matches what was sent
    # In reality, compare against Redis or your OTP provider
    if request.code_or_document == "123456": # Dummy check
        verification.status = "VERIFIED"
        verification.verified_at = datetime.now(timezone.utc)
    else:
        verification.status = "REJECTED"
        
    db.commit()
    db.refresh(verification)
    return verification