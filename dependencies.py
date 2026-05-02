from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import jwt
from sqlalchemy.orm import Session
from pydantic import ValidationError

# Import your models, database session, and utils
from model import User
from database import get_db

from utils import SECRET_KEY, ALGORITHM


# This tells FastAPI where the client should go to get a token
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    """
    Dependency to get the current authenticated user.
    It validates the JWT, extracts the user ID, and queries the database.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    try:
        # Decode the JWT token
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        
        if user_id is None:
            raise credentials_exception
            
    except (jwt.PyJWTError, ValidationError):
        raise credentials_exception

    # Fetch the user from the database
    user = db.query(User).filter(User.id == user_id).first()
    
    if user is None:
        raise credentials_exception
        
    if user.account_status != "ACTIVE":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Account is not active"
        )
        
    return user

def get_admin_user(current_user: User = Depends(get_current_user)):
    """
    Dependency that enforces Role-Based Access Control (RBAC).
    It checks if the authenticated user has the 'SUPERADMIN' role.
    """
    # current_user.roles uses the SQLAlchemy relationship we defined earlier
    # It checks if ANY of the user's roles match the name "SUPERADMIN"
    is_admin = any(role.name == "SUPERADMIN" for role in current_user.roles)
    
    if not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have sufficient permissions to access this resource"
        )
        
    return current_user