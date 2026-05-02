from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Any

# Import schemas, models, and dependencies
from schema import UserResponse, UserUpdateRequest
from model import User
from dependencies import get_db, get_current_user

router = APIRouter(prefix="/api/v1/users", tags=["User Profile"])

@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: User = Depends(get_current_user)) -> Any:
    """
    Returns the currently authenticated user's profile.
    Pydantic automatically strips the password_hash based on the UserResponse schema.
    """
    return current_user


@router.patch("/me", response_model=UserResponse)
def update_my_profile(
    update_data: UserUpdateRequest, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
) -> Any:
    """
    Updates specific fields on the user's profile.
    """
    # exclude_unset=True ensures we only update fields the user actually sent in the request
    update_dict = update_data.model_dump(exclude_unset=True)
    
    for key, value in update_dict.items():
        setattr(current_user, key, value)
        
    db.add(current_user)
    db.commit()
    db.refresh(current_user)
    
    return current_user