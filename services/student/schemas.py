from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from uuid import UUID
from datetime import date, datetime

# --- Address Schemas ---
class AddressBase(BaseModel):
    street_address: str
    city: str
    state: str
    postal_code: str
    country: str = "India"

class AddressCreate(AddressBase):
    pass

class AddressResponse(AddressBase):
    id: UUID  # <--- UUID here
    class Config:
        from_attributes = True

# --- Guardian Schemas ---
class GuardianBase(BaseModel):
    father_name: str
    mother_name: str
    primary_phone: str = Field(..., min_length=10, max_length=15)
    secondary_phone: Optional[str] = None
    email: Optional[EmailStr] = None
    occupation: Optional[str] = None

class GuardianCreate(GuardianBase):
    pass

class GuardianResponse(GuardianBase):
    id: UUID  # <--- UUID here
    class Config:
        from_attributes = True

# --- Student Schemas ---
class StudentBase(BaseModel):
    first_name: str
    last_name: str
    admission_no: str
    dob: date
    gender: str
    blood_group: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None

class StudentCreate(StudentBase):
    # Nested Creates allow sending everything in one JSON
    address: Optional[AddressCreate] = None
    guardian: Optional[GuardianCreate] = None

class StudentResponse(StudentBase):
    id: UUID  # <--- UUID here
    created_at: datetime
    # Nested Responses
    address: Optional[AddressResponse] = None
    guardian: Optional[GuardianResponse] = None

    class Config:
        from_attributes = True