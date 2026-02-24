"""
Security Utilities
Handles password hashing, JWT generation, and API key verification.
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Optional, Union, Any
from jose import jwt
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer, APIKeyHeader
from fastapi import Depends, HTTPException, status
from sqlalchemy.orm import Session

from ..core.config import get_settings
from ..db.session import get_db
from ..models import User, ApiKey

settings = get_settings()

# Password hashing using Argon2 (modern, secure, memory-hard)
pwd_context = CryptContext(schemes=["argon2"], deprecated="auto")

# JWT configuration
SECRET_KEY = settings.secret_key
ALGORITHM = settings.algorithm
ACCESS_TOKEN_EXPIRE_MINUTES = settings.access_token_expire_minutes

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(subject: Union[str, Any], expires_delta: timedelta = None) -> str:
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode = {"exp": expire, "sub": str(subject)}
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    """Validate JWT and return user"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise credentials_exception
    except Exception:
        raise credentials_exception
    
    try:
        uuid_obj = uuid.UUID(user_id)
    except ValueError:
        raise credentials_exception

    user = db.query(User).filter(User.id == uuid_obj).first()
    if user is None:
        raise credentials_exception
    return user

async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user

async def verify_api_key(
    api_key: str = Depends(api_key_header), 
    db: Session = Depends(get_db)
) -> Optional[User]:
    """
    Validate API key from X-API-Key header.
    Returns the associated user if valid, else None (or raises if enforcing).
    
    Note: API keys are stored as hashes, so we must iterate through active keys
    and verify the hash against the provided key.
    """
    if not api_key:
        return None  # Or raise if strict
    
    # Get all active API keys (we need to verify hash for each)
    active_keys = db.query(ApiKey).filter(ApiKey.is_active == True).all()
    
    # Check if key has expired
    now = datetime.now(timezone.utc)
    
    for key_record in active_keys:
        # Skip expired keys
        if key_record.expires_at and key_record.expires_at < now:
            continue
            
        # Verify the provided key against the stored hash
        if verify_password(api_key, key_record.key_hash):
            # Update usage stats
            key_record.last_used_at = now
            db.commit()
            
            # Load and return the associated user
            user = db.query(User).filter(User.id == key_record.user_id).first()
            return user
    
    return None  # Invalid key

def get_api_user_or_jwt_user(
    api_key_user: Optional[User] = Depends(verify_api_key),
    jwt_user: Optional[User] = Depends(get_current_user)
) -> User:
    """Allow access via either API Key or JWT"""
    if api_key_user:
        return api_key_user
    if jwt_user:
        return jwt_user
        
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not authenticated"
    )
