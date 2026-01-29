from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import date

# --- Course ---
class CourseCreate(BaseModel):
    name: str
    duration: str

class CourseResponse(CourseCreate):
    id: UUID
    class Config:
        from_attributes = True

# --- Subject ---
class SubjectCreate(BaseModel):
    course_id: UUID
    name: str
    code: str
    credits: int

class SubjectResponse(SubjectCreate):
    id: UUID
    class Config:
        from_attributes = True

# --- Section ---
class SectionCreate(BaseModel):
    course_id: UUID
    name: str
    room_number: str

class SectionResponse(SectionCreate):
    id: UUID
    class Config:
        from_attributes = True

# --- Attendance ---
class AttendanceCreate(BaseModel):
    section_id: UUID
    student_id: UUID
    date: date
    status: str
    remarks: Optional[str] = None

class AttendanceResponse(AttendanceCreate):
    id: UUID
    class Config:
        from_attributes = True