from pydantic import BaseModel, EmailStr
from typing import Optional
from uuid import UUID

class IdentityCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    first_name: str
    last_name: str
    # Tenant ID would be handled automatically in headers in prod
    
class IdentityResponse(BaseModel):
    id: UUID
    username: str
    email: str
    status: str
    type: str
    
    class Config:
        from_attributes = True

class TokenResponse(BaseModel):
    access_token: str
    token_type: str