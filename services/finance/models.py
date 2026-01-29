from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.dialects.postgresql import UUID
from common.security_base import SecurityBase

class FeeStructure(SecurityBase):
    __tablename__ = "fee_structures_v2"
    
    # Logical Link to Academic Service (Course UUID)
    course_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    category = Column(String) # "Tuition", "Lab", "Transport"
    amount = Column(Float, nullable=False)
    year = Column(Integer, nullable=False)

class Invoice(SecurityBase):
    """The Demand Note (Bill)"""
    __tablename__ = "invoices_v2"
    
    # Logical Link to Student Service (Student UUID)
    student_id = Column(UUID(as_uuid=True), index=True, nullable=False)
    
    fee_structure_id = Column(UUID(as_uuid=True), ForeignKey("fee_structures_v2.id"))
    amount_due = Column(Float, nullable=False)
    due_date = Column(DateTime)
    status = Column(String, default="UNPAID") # "PAID", "PARTIAL", "OVERDUE"

class Transaction(SecurityBase):
    """The Payment (Immutable Ledger Entry)"""
    __tablename__ = "transactions_v2"
    
    invoice_id = Column(UUID(as_uuid=True), ForeignKey("invoices_v2.id"), nullable=False)
    amount = Column(Float, nullable=False)
    method = Column(String) # "ONLINE", "CASH", "CHEQUE"
    transaction_ref_id = Column(String, unique=True) # Bank Reference ID
    status = Column(String) # "SUCCESS", "FAILED"
    
    # Note: No 'Update' logic will ever touch this table.