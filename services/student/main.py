from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload # <--- IMPORT THIS

from common.database import Database
from common.auth_deps import get_current_user, CurrentUser
from common.audit_client import AuditLogger
from services.student import models, schemas

app = FastAPI(title="Student Service (V2 - Secure)")
db_instance = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/student_db")

@app.post("/students", response_model=schemas.StudentResponse)
async def create_student(
    student: schemas.StudentCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(db_instance.get_session)
):
    # 1. Check Duplicates
    result = await db.execute(select(models.Student).where(models.Student.admission_no == student.admission_no))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Admission number already exists")

    # 2. Extract Nested Data
    student_data = student.model_dump(exclude={"address", "guardian"})
    
    # 3. Create Main Student Object
    new_student = models.Student(**student_data)
    new_student.created_by = user.id
    new_student.update_hash()

    # 4. Handle Address
    if student.address:
        new_address = models.StudentAddress(**student.address.model_dump())
        new_address.created_by = user.id
        new_address.update_hash()
        new_student.address = new_address

    # 5. Handle Guardian
    if student.guardian:
        new_guardian = models.Guardian(**student.guardian.model_dump())
        new_guardian.created_by = user.id
        new_guardian.update_hash()
        new_student.guardian = new_guardian

    db.add(new_student)
    await db.commit()
    
    # --- THE FIX IS HERE ---
    # Instead of just `await db.refresh(new_student)`, we execute a new query
    # that explicitly loads 'address' and 'guardian' using selectinload.
    
    stmt = (
        select(models.Student)
        .options(selectinload(models.Student.address), selectinload(models.Student.guardian))
        .where(models.Student.id == new_student.id)
    )
    
    result = await db.execute(stmt)
    refreshed_student = result.scalars().first()
    # -----------------------

    # 6. Audit Log
    await AuditLogger.log(
        actor_id=user.id,
        event_type="STUDENT_ADMISSION",
        service_name="student-service",
        target_resource="students_v2",
        target_id=refreshed_student.id,
        changes={"admission_no": refreshed_student.admission_no, "name": f"{refreshed_student.first_name} {refreshed_student.last_name}"},
        severity="INFO"
    )

    return refreshed_student