from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import uuid
from typing import Any

from model import User, Role, UserRole
from dependencies import get_db, get_admin_user 

router = APIRouter(prefix="/api/v1/admin", tags=["Admin & RBAC"])

@router.patch("/users/{user_id}/status")
def change_user_status(
    user_id: uuid.UUID,
    new_status: str, # ACTIVE, SUSPENDED, BLOCKED
    # admin_user: User = Depends(get_admin_user), 
    db: Session = Depends(get_db)
) -> Any:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    user.account_status = new_status
    db.commit()
    return {"message": f"User status updated to {new_status}"}

@router.post("/users/{user_id}/roles/{role_id}")
def assign_role_to_user(
    user_id: uuid.UUID,
    role_id: uuid.UUID,
    # admin_user: User = Depends(get_admin_user), 
    db: Session = Depends(get_db)
) -> Any:
    # Check if assignment already exists
    existing_link = db.query(UserRole).filter_by(user_id=user_id, role_id=role_id).first()
    if existing_link:
        raise HTTPException(status_code=400, detail="Role already assigned to user")

    new_role_link = UserRole(user_id=user_id, role_id=role_id)
    db.add(new_role_link)
    db.commit()
    
    return {"message": "Role successfully assigned"}

