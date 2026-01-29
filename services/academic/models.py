from sqlalchemy import Column, String, ForeignKey, Time, Date, Integer
from sqlalchemy.dialects.postgresql import UUID
from common.security_base import SecurityBase

# 1. Course (The Root Entity)
class Course(SecurityBase):
    __tablename__ = "courses_v2"
    
    name = Column(String, nullable=False) # e.g., "B.Tech CS"
    duration = Column(String) # "4 Years"
    
    # We can add 'department_head_id' (UUID) later

# 2. Subject (Linked to Course)
class Subject(SecurityBase):
    __tablename__ = "subjects_v2"
    
    course_id = Column(UUID(as_uuid=True), ForeignKey("courses_v2.id"), nullable=False)
    name = Column(String, nullable=False)
    code = Column(String, index=True) # "CS101"
    credits = Column(Integer)

# 3. Section (Classroom grouping)
class Section(SecurityBase):
    __tablename__ = "sections_v2"
    
    course_id = Column(UUID(as_uuid=True), ForeignKey("courses_v2.id"), nullable=False)
    name = Column(String) # "Section A"
    room_number = Column(String)

# 4. Attendance (Links Student UUID to Section UUID)
class Attendance(SecurityBase):
    __tablename__ = "attendance_v2"
    
    section_id = Column(UUID(as_uuid=True), ForeignKey("sections_v2.id"), nullable=False)
    student_id = Column(UUID(as_uuid=True), index=True, nullable=False) # Logical Link to Student Service
    date = Column(Date, nullable=False)
    status = Column(String) # "PRESENT", "ABSENT", "LATE"
    remarks = Column(String, nullable=True)