from fastapi import FastAPI, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from common.database import Database
from common.auth_deps import get_current_user, CurrentUser
from common.audit_client import AuditLogger
from services.exam import models, schemas

app = FastAPI(title="Examination Service (V2 - Secure)")
db_instance = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/exam_db")

@app.post("/exams", response_model=schemas.ExamResponse)
async def schedule_exam(
    exam: schemas.ExamCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(db_instance.get_session)
):
    new_exam = models.Exam(**exam.model_dump())
    new_exam.created_by = user.id
    new_exam.update_hash()
    
    db.add(new_exam)
    await db.commit()
    await db.refresh(new_exam)
    
    # Audit Log
    await AuditLogger.log(
        actor_id=user.id,
        event_type="EXAM_SCHEDULED",
        service_name="exam-service",
        target_resource="exams_v2",
        target_id=new_exam.id,
        changes={"name": new_exam.name},
        severity="INFO"
    )
    return new_exam

@app.post("/results", response_model=schemas.ResultResponse)
async def publish_result(
    result: schemas.ResultCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(db_instance.get_session)
):
    new_result = models.Result(**result.model_dump())
    new_result.created_by = user.id
    new_result.update_hash() # <--- CRITICAL: Seals the marks against tampering
    
    db.add(new_result)
    await db.commit()
    await db.refresh(new_result)
    
    # Audit Log (High Severity)
    await AuditLogger.log(
        actor_id=user.id,
        event_type="RESULT_PUBLISHED",
        service_name="exam-service",
        target_resource="results_v2",
        target_id=new_result.id,
        changes={"marks": new_result.marks, "grade": new_result.grade},
        severity="WARNING" # Marking as WARNING so admins review it
    )
    return new_result