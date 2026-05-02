from pydantic import BaseModel, ConfigDict, EmailStr, Field
from typing import Optional, List
from uuid import UUID
from datetime import datetime, date

class ORMBaseModel(BaseModel):
    id: UUID
    created_at: datetime
    updated_at: Optional[datetime] = None

    # This allows Pydantic to read data directly from SQLAlchemy objects
    model_config = ConfigDict(from_attributes=True)


class RegisterRequest(BaseModel):
    first_name: str = Field(..., max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    email: EmailStr
    password: str = Field(..., min_length=8, description="Must be at least 8 characters")
    phone_number: Optional[str] = Field(None, max_length=20)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    device_type: str = Field(default="DESKTOP", pattern="^(MOBILE|DESKTOP)$")
    device_name: Optional[str] = Field(None, max_length=255)
    created_by:str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int

class SessionResponse(ORMBaseModel):
    device_info: Optional[str]
    last_used_at: Optional[datetime]
    expires_at: datetime



class UserResponse(ORMBaseModel):
    first_name: str
    last_name: Optional[str]
    email: EmailStr
    phone_number: Optional[str]
    date_of_birth: Optional[date]
    gender: Optional[str] # MALE/FEMALE/OTHER
    bio: Optional[str]
    account_status: str
    media_id: Optional[UUID]

class UserUpdateRequest(BaseModel):
    # Everything is optional because a PATCH request only updates provided fields
    first_name: Optional[str] = Field(None, max_length=100)
    last_name: Optional[str] = Field(None, max_length=100)
    phone_number: Optional[str] = Field(None, max_length=20)
    date_of_birth: Optional[date] = None
    gender: Optional[str] = Field(None, pattern="^(MALE|FEMALE|OTHER)$")
    bio: Optional[str] = None

class VerificationCreateRequest(BaseModel):
    verification_type: str = Field(..., pattern="^(EMAIL|PHONE|PAN)$")
    value: str = Field(..., max_length=255)

class VerificationVerifyRequest(BaseModel):
    code_or_document: str = Field(..., description="The OTP code or document reference")

class VerificationResponse(ORMBaseModel):
    verification_type: str
    value: str
    status: str # PENDING/VERIFIED/REJECTED
    verified_at: Optional[datetime]


class AddressBase(BaseModel):
    address_type: str = Field(..., pattern="^(SHIPPING|BILLING)$")
    contact_name: str = Field(..., max_length=100)
    address_line1: str = Field(..., max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: str = Field(..., max_length=100)
    state: str = Field(..., max_length=100)
    country_code: str = Field(..., max_length=10)
    postal_code: str = Field(..., max_length=20)
    is_primary: bool = False

class AddressCreateRequest(AddressBase):
    pass

class AddressUpdateRequest(BaseModel):
    address_type: Optional[str] = Field(None, pattern="^(SHIPPING|BILLING)$")
    contact_name: Optional[str] = Field(None, max_length=100)
    address_line1: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    is_primary: Optional[bool] = None

class AddressResponse(AddressBase, ORMBaseModel):
    pass