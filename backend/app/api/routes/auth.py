from datetime import datetime, timedelta
from typing import List
from pydantic import BaseModel
import secrets
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from ...core.security import (
    create_access_token, 
    get_password_hash, 
    verify_password,
    get_current_active_user,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
from ...models import get_db, User, ApiKey
from ...core.limiter import limiter
from fastapi import APIRouter, Depends, HTTPException, status, Request

router = APIRouter(prefix="/auth", tags=["Authentication"])

# --- Schemas ---
class Token(BaseModel):
    access_token: str
    token_type: str

class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str = None

class UserOut(BaseModel):
    id: int
    email: str
    full_name: str = None
    is_active: bool
    
    class Config:
        orm_mode = True

class ApiKeyCreate(BaseModel):
    name: str

class ApiKeyOut(BaseModel):
    key: str
    name: str
    created_at: datetime
    
    class Config:
        orm_mode = True


# --- Endpoints ---

@router.post("/register", response_model=UserOut)
@limiter.limit("5/minute")
async def register(request: Request, user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    existing_user = db.query(User).filter(User.email == user_in.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
        
    hashed_password = get_password_hash(user_in.password)
    new_user = User(
        email=user_in.email,
        hashed_password=hashed_password,
        full_name=user_in.full_name
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
async def login(request: Request, form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    """Login to get access token"""
    user = db.query(User).filter(User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        subject=user.id, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/api-keys", response_model=ApiKeyOut)
async def create_api_key(
    key_in: ApiKeyCreate, 
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate a new API key for the current user"""
    # Generate secure 32-char key
    raw_key = secrets.token_urlsafe(32)
    api_key_str = f"vf_{raw_key}"  # Prefix for identification
    
    new_key = ApiKey(
        key=api_key_str,
        name=key_in.name,
        user_id=current_user.id
    )
    db.add(new_key)
    db.commit()
    db.refresh(new_key)
    return new_key

@router.get("/me", response_model=UserOut)
async def read_users_me(current_user: User = Depends(get_current_active_user)):
    """Get current user details"""
    return current_user
