from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Any
import uuid

from schema import AddressCreateRequest, AddressUpdateRequest, AddressResponse
from model import Address, User
from dependencies import get_db, get_current_user

router = APIRouter(prefix="/api/v1/users/me/addresses", tags=["User Addresses"])

@router.post("", response_model=AddressResponse, status_code=status.HTTP_201_CREATED)
def create_address(
    request: AddressCreateRequest, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
) -> Any:
    # If this is the first address or set to primary, unset other primaries
    if request.is_primary:
        db.query(Address).filter(
            Address.entity_id == current_user.id,
            Address.entity_type == "USER"
        ).update({"is_primary": False})

    new_address = Address(
        entity_type="USER",
        entity_id=current_user.id,
        **request.model_dump()
    )
    db.add(new_address)
    db.commit()
    db.refresh(new_address)
    return new_address

@router.get("", response_model=List[AddressResponse])
def get_all_addresses(
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
) -> Any:
    return db.query(Address).filter(
        Address.entity_id == current_user.id,
        Address.entity_type == "USER",
        Address.delete_status == False
    ).all()

@router.patch("/{address_id}/primary", response_model=AddressResponse)
def set_primary_address(
    address_id: uuid.UUID, 
    current_user: User = Depends(get_current_user), 
    db: Session = Depends(get_db)
) -> Any:
    # First, verify the address belongs to the user
    target_address = db.query(Address).filter(
        Address.id == address_id,
        Address.entity_id == current_user.id
    ).first()
    
    if not target_address:
        raise HTTPException(status_code=404, detail="Address not found")

    # Unset existing primary address
    db.query(Address).filter(
        Address.entity_id == current_user.id,
        Address.entity_type == "USER"
    ).update({"is_primary": False})

    # Set new primary
    target_address.is_primary = True
    db.commit()
    db.refresh(target_address)
    return target_address