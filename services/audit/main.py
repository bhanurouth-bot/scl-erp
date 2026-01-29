from fastapi import FastAPI, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from common.database import Database
from services.audit import models, schemas

app = FastAPI(title="Audit Service (Forensics)")

# Connect to AUDIT DB
db_instance = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/audit_db")

@app.post("/logs", response_model=schemas.AuditLogResponse)
async def create_audit_log(
    log: schemas.AuditLogCreate,
    db: AsyncSession = Depends(db_instance.get_session)
):
    new_log = models.AuditLog(**log.model_dump())
    new_log.update_hash() # Tamper Proofing
    
    db.add(new_log)
    await db.commit()
    await db.refresh(new_log)
    return new_log

@app.get("/logs", response_model=list[schemas.AuditLogResponse])
async def view_logs(
    severity: str = None,
    limit: int = 50,
    db: AsyncSession = Depends(db_instance.get_session)
):
    query = select(models.AuditLog).order_by(models.AuditLog.timestamp.desc()).limit(limit)
    
    if severity:
        query = query.where(models.AuditLog.severity == severity)
        
    result = await db.execute(query)
    return result.scalars().all()