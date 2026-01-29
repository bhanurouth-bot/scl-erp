from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from common.database import Database
from common.auth_deps import get_current_user, CurrentUser
from common.audit_client import AuditLogger
from services.finance import models, schemas

app = FastAPI(title="Finance Service (V2 - Secure)")
db_instance = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/finance_db")

# --- Fees ---
@app.post("/fees", response_model=schemas.FeeResponse)
async def set_fee_structure(
    fee: schemas.FeeStructureCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(db_instance.get_session)
):
    new_fee = models.FeeStructure(**fee.model_dump())
    new_fee.created_by = user.id
    new_fee.update_hash()
    
    db.add(new_fee)
    await db.commit()
    await db.refresh(new_fee)
    return new_fee

# --- Invoices ---
@app.post("/invoices", response_model=schemas.InvoiceResponse)
async def generate_invoice(
    invoice: schemas.InvoiceCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(db_instance.get_session)
):
    new_invoice = models.Invoice(**invoice.model_dump())
    new_invoice.created_by = user.id
    new_invoice.update_hash()
    
    db.add(new_invoice)
    await db.commit()
    await db.refresh(new_invoice)
    
    await AuditLogger.log(
        actor_id=user.id,
        event_type="INVOICE_GENERATED",
        service_name="finance-service",
        target_resource="invoices_v2",
        target_id=new_invoice.id,
        changes={"amount": new_invoice.amount_due},
        severity="INFO"
    )
    return new_invoice

# --- Payments (The Critical Path) ---
@app.post("/payments", response_model=schemas.TransactionResponse)
async def process_payment(
    txn: schemas.TransactionCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(db_instance.get_session)
):
    # 1. Verify Invoice
    result = await db.execute(select(models.Invoice).where(models.Invoice.id == txn.invoice_id))
    invoice = result.scalars().first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    # 2. Record Transaction (Immutable)
    new_txn = models.Transaction(**txn.model_dump(), status="SUCCESS")
    new_txn.created_by = user.id
    new_txn.update_hash() # Tamper Proofing
    
    db.add(new_txn)
    
    # 3. Update Invoice Status
    # Simple logic: If payment matches due amount, mark PAID.
    # (Production would sum all transactions vs total due)
    if txn.amount >= invoice.amount_due:
        invoice.status = "PAID"
        invoice.update_hash() # Re-hash because status changed
    else:
        invoice.status = "PARTIAL"
        invoice.update_hash()

    await db.commit()
    await db.refresh(new_txn)
    
    # 4. Audit Log (CRITICAL)
    await AuditLogger.log(
        actor_id=user.id,
        event_type="PAYMENT_RECEIVED",
        service_name="finance-service",
        target_resource="transactions_v2",
        target_id=new_txn.id,
        changes={"amount": txn.amount, "ref": txn.transaction_ref_id},
        severity="CRITICAL" 
    )
    
    return new_txn