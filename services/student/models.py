from sqlalchemy import Column, String, Date, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from common.security_base import SecurityBase

class Student(SecurityBase):
    __tablename__ = "students_v2"

    # Core Identity
    admission_no = Column(String, unique=True, index=True, nullable=False)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    dob = Column(Date, nullable=False)
    gender = Column(String, nullable=False)
    blood_group = Column(String, nullable=True)
    
    # Contact (PII)
    email = Column(String, nullable=True)
    phone = Column(String, nullable=True)
    
    # Relationships
    address = relationship("StudentAddress", uselist=False, back_populates="student", cascade="all, delete-orphan")
    guardian = relationship("Guardian", uselist=False, back_populates="student", cascade="all, delete-orphan")

class StudentAddress(SecurityBase):
    __tablename__ = "student_addresses_v2"
    
    student_id = Column(UUID(as_uuid=True), ForeignKey("students_v2.id"), nullable=False)
    street_address = Column(String)
    city = Column(String)
    state = Column(String)
    postal_code = Column(String)
    country = Column(String, default="India")
    
    student = relationship("Student", back_populates="address")

class Guardian(SecurityBase):
    __tablename__ = "guardians_v2"
    
    student_id = Column(UUID(as_uuid=True), ForeignKey("students_v2.id"), nullable=False)
    father_name = Column(String)
    mother_name = Column(String)
    primary_phone = Column(String)
    secondary_phone = Column(String, nullable=True)
    email = Column(String, nullable=True)
    occupation = Column(String, nullable=True)
    
    student = relationship("Student", back_populates="guardian")