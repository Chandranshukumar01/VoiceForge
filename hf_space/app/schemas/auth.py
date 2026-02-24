from pydantic import BaseModel, ConfigDict, Field, EmailStr
from typing import Optional, List
from datetime import datetime
from uuid import UUID

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenPayload(BaseModel):
    sub: Optional[UUID] = None

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None

class UserOut(BaseModel):
    id: UUID
    email: EmailStr
    full_name: Optional[str] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)

class ApiKeyCreate(BaseModel):
    name: str

class ApiKeyOut(BaseModel):
    key: str
    name: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
