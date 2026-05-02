from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
from typing import Any

# Import your schemas and models here

from schema import UserResponse,RegisterRequest,TokenResponse
from schema import RegisterRequest, LoginRequest, TokenResponse, UserResponse
from model import User, UserLoginLog, UserSession
from dependencies import get_db
from utils import verify_password, get_password_hash, create_access_token


router = APIRouter(prefix="/api/v1/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register_user(request: RegisterRequest, db: Session = Depends(get_db)) -> Any:
    # 1. Check if email already exists
    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    print(request.password)
    # 2. Create the new user object
    new_user = User(
        first_name=request.first_name,
        last_name=request.last_name,
        email=request.email,
        phone_number=request.phone_number,
        password_hash=get_password_hash(request.password), # Hashing the password
        account_status="ACTIVE",
        created_by=request.email # Setting default status
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user


@router.post("/login", response_model=TokenResponse)
def login_user(request: LoginRequest, db: Session = Depends(get_db)) -> Any:
    user = db.query(User).filter(User.email == request.email).first()
    
    # 1. Setup the login log entry
    login_log = UserLoginLog(
        user_id=user.id if user else None,
        login_type="PASSWORD",
        device_type=request.device_type,
        device_name=request.device_name,
        login_status="FAILED" ,# Default to failed, change to success if auth passes
        created_by=request.created_by 
    )

    # 2. Verify user and password
    if not user or not verify_password(request.password, user.password_hash):
        login_log.failure_reason = "Invalid credentials"
        if user: db.add(login_log); db.commit()
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if user.account_status != "ACTIVE":
        login_log.failure_reason = f"Account {user.account_status}"
        db.add(login_log); db.commit()
        raise HTTPException(status_code=403, detail="Account is not active")

    # 3. Authentication successful, update log status[cite: 1]
    login_log.login_status = "SUCCESS"
    db.add(login_log)

    # 4. Create Session and Tokens[cite: 1]
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_access_token(data={"sub": str(user.id)}, expires_delta=timedelta(days=7))
    
    new_session = UserSession(
        user_id=user.id,
        refresh_token=refresh_token,
        device_info=request.device_name or request.device_type,
        expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        last_used_at=datetime.now(timezone.utc),
        created_by=request.created_by 
    )
    db.add(new_session)
    
    # 5. Update user's last login ID[cite: 1]
    db.flush() # Flush to get the login_log.id
    user.last_login_id = login_log.id
    
    db.commit()

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": 3600 # Assume 1 hour access token
    }

