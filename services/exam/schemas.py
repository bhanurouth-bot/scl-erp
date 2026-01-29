from pydantic import BaseModel
from uuid import UUID
from typing import Optional

class ExamCreate(BaseModel):
    name: str
    course_id: UUID
    exam_type: str

class ExamResponse(ExamCreate):
    id: UUID
    class Config:
        from_attributes = True

class ResultCreate(BaseModel):
    exam_id: UUID
    student_id: UUID
    marks: int
    grade: str
    remarks: str = None

class ResultResponse(ResultCreate):
    id: UUID
    remarks: Optional[str] = None  # <--- CHANGE THIS (Added Optional and default None)
    
    class Config:
        from_attributes = True