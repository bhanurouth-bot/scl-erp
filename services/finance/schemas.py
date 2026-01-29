from pydantic import BaseModel
from typing import Optional
from uuid import UUID
from datetime import datetime

# --- Fee Structure ---
class FeeStructureCreate(BaseModel):
    course_id: UUID
    category: str
    amount: float
    year: int

class FeeResponse(FeeStructureCreate):
    id: UUID
    class Config:
        from_attributes = True

# --- Invoice ---
class InvoiceCreate(BaseModel):
    student_id: UUID
    fee_structure_id: UUID
    amount_due: float
    due_date: datetime

class InvoiceResponse(InvoiceCreate):
    id: UUID
    status: str
    class Config:
        from_attributes = True

# --- Transaction ---
class TransactionCreate(BaseModel):
    invoice_id: UUID
    amount: float
    method: str
    transaction_ref_id: str

class TransactionResponse(TransactionCreate):
    id: UUID
    status: str
    created_at: datetime
    class Config:
        from_attributes = True