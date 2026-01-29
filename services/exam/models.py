from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from common.security_base import SecurityBase

class Exam(SecurityBase):
    __tablename__ = "exams_v2"
    
    # Logical Link to Academic Service (Course UUID)
    course_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    name = Column(String, nullable=False) # "Finals 2026"
    exam_type = Column(String) # "Written", "Practical"
    
    # In production, we'd add 'max_marks', 'passing_marks' here

class Result(SecurityBase):
    __tablename__ = "results_v2"
    
    exam_id = Column(UUID(as_uuid=True), ForeignKey("exams_v2.id"), nullable=False)
    
    # Logical Link to Student Service (Student UUID)
    student_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    
    marks = Column(Integer, nullable=False)
    grade = Column(String, nullable=False) # "A", "B", "F"
    remarks = Column(String, nullable=True)

    # SecurityBase already provides 'row_hash' here.
    # Any direct SQL update to 'marks' without updating 'row_hash' is detectable.