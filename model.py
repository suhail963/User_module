import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Boolean, DateTime, Date, Text, ForeignKey, Numeric
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.sql import func
from database import Base

class BaseModel(Base):
    __abstract__ = True  # Tells SQLAlchemy not to create a table for this class

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    created_by: Mapped[str] = mapped_column(String(255))
    
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), onupdate=func.now())
    updated_by: Mapped[str | None] = mapped_column(String(255))
    
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    deleted_by: Mapped[str | None] = mapped_column(String(255))
    delete_status: Mapped[bool] = mapped_column(Boolean, default=False)


class Role(BaseModel):
    __tablename__ = "roles"

    name: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    description: Mapped[str | None] = mapped_column(String(255))

    # Relationships
    users: Mapped[list["User"]] = relationship(secondary="user_roles", back_populates="roles")


class User(BaseModel):
    __tablename__ = "users"

    first_name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str | None] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    phone_number: Mapped[str | None] = mapped_column(String(20), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    
    date_of_birth: Mapped[datetime | None] = mapped_column(Date)
    gender: Mapped[str | None] = mapped_column(String(20)) # MALE/FEMALE/OTHER
    bio: Mapped[str | None] = mapped_column(Text)
    
    media_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("media.id"))
    
    account_status: Mapped[str] = mapped_column(String(30), default="PENDING") # ACTIVE/SUSPENDED/PENDING/BLOCKED
    last_login_id: Mapped[uuid.UUID | None] = mapped_column(ForeignKey("user_login_logs.id", use_alter=True))
    password_changed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Relationships
    roles: Mapped[list["Role"]] = relationship(secondary="user_roles", back_populates="users")
    sessions: Mapped[list["UserSession"]] = relationship(back_populates="user")
    login_logs: Mapped[list["UserLoginLog"]] = relationship(back_populates="user", foreign_keys="[UserLoginLog.user_id]")


class UserRole(Base):
    __tablename__ = "user_roles"
    
    # Notice this doesn't inherit from BaseModel based on your PDF, just a join table
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)
    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class UserLoginLog(BaseModel):
    __tablename__ = "user_login_logs"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    login_type: Mapped[str] = mapped_column(String(50)) # PASSWORD/OTP
    device_type: Mapped[str] = mapped_column(String(50)) # MOBILE/DESKTOP
    device_id: Mapped[str | None] = mapped_column(String(255))
    device_name: Mapped[str | None] = mapped_column(String(255))
    ip_address: Mapped[str | None] = mapped_column(String(45))
    login_status: Mapped[str] = mapped_column(String(20)) # SUCCESS/FAILED
    is_logout: Mapped[bool] = mapped_column(Boolean, default=False)
    failure_reason: Mapped[str | None] = mapped_column(String(255))

    user: Mapped["User"] = relationship(back_populates="login_logs", foreign_keys=[user_id])


class UserSession(BaseModel):
    __tablename__ = "user_sessions"

    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    refresh_token: Mapped[str] = mapped_column(String(512), unique=True, index=True)
    device_info: Mapped[str | None] = mapped_column(String(255))
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    last_used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user: Mapped["User"] = relationship(back_populates="sessions")

class Verification(BaseModel):
    __tablename__ = "verifications"

    ref_id: Mapped[uuid.UUID] = mapped_column(index=True)
    ref_type: Mapped[str] = mapped_column(String(50)) # USER/VENDOR
    verification_type: Mapped[str] = mapped_column(String(50)) # EMAIL/PHONE/PAN
    value: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(20), default="PENDING") # PENDING/VERIFIED/REJECTED
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    verified_by: Mapped[uuid.UUID | None] = mapped_column(index=True)


class Address(BaseModel):
    __tablename__ = "addresses"

    entity_type: Mapped[str] = mapped_column(String(20)) # USER/VENDOR
    entity_id: Mapped[uuid.UUID] = mapped_column(index=True)
    address_type: Mapped[str] = mapped_column(String(20)) # SHIPPING/BILLING
    
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False)
    is_selected: Mapped[bool] = mapped_column(Boolean, default=False)
    
    contact_name: Mapped[str] = mapped_column(String(100))
    address_line1: Mapped[str] = mapped_column(String(255))
    address_line2: Mapped[str | None] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(100))
    state: Mapped[str] = mapped_column(String(100))
    country_code: Mapped[str] = mapped_column(String(10)) # ISO Code
    postal_code: Mapped[str] = mapped_column(String(20), index=True)
    
    latitude: Mapped[float | None] = mapped_column(Numeric(9, 6))
    longitude: Mapped[float | None] = mapped_column(Numeric(9, 6))
    google_address: Mapped[str | None] = mapped_column(String(255))

class Media(BaseModel):
    __tablename__ = "media"

    title: Mapped[str | None] = mapped_column(String(255))
    
    # Polymorphic relationship columns[cite: 1]
    ref_id: Mapped[uuid.UUID] = mapped_column(index=True)
    ref_type: Mapped[str] = mapped_column(String(50)) # USER or VENDOR
    
    image_type: Mapped[str] = mapped_column(String(50)) # e.g., Jpeg/png/jpg
    file_path: Mapped[str] = mapped_column(String(512)) # Internal storage path
    file_url: Mapped[str] = mapped_column(String(512))  # Publicly accessible URL
    status: Mapped[str] = mapped_column(String(20), default="PENDING") # ACTIVE/INACTIVE/PENDING