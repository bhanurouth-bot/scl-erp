from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional

# Base Schema
class UserBase(BaseModel):
    username: str
    email: EmailStr

# Input for Registration
class UserCreate(UserBase):
    password: str = Field(min_length=8)
    institute_id: int

# Output for Responses (Never return password!)
class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

# Input for Login
class TokenRequest(BaseModel):
    username: str
    password: str

# Output for Token
class Token(BaseModel):
    access_token: str
    token_type: str