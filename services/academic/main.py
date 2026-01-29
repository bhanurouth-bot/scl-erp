from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from common.database import Database
from common.auth_deps import get_current_user, CurrentUser
from common.audit_client import AuditLogger
from services.academic import models, schemas

app = FastAPI(title="Academic Service (V2 - Secure)")
db_instance = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/academic_db")

# --- Course ---
@app.post("/courses", response_model=schemas.CourseResponse)
async def create_course(
    course: schemas.CourseCreate, 
    user: CurrentUser = Depends(get_current_user), 
    db: AsyncSession = Depends(db_instance.get_session)
):
    new_course = models.Course(**course.model_dump())
    new_course.created_by = user.id
    new_course.update_hash()
    
    db.add(new_course)
    await db.commit()
    await db.refresh(new_course)
    
    # Auto-Audit
    await AuditLogger.log(
        actor_id=user.id,
        event_type="COURSE_CREATED",
        service_name="academic-service",
        target_resource="courses_v2",
        target_id=new_course.id,
        changes={"name": new_course.name},
        severity="INFO"
    )
    return new_course

@app.get("/courses", response_model=list[schemas.CourseResponse])
async def list_courses(db: AsyncSession = Depends(db_instance.get_session)):
    result = await db.execute(select(models.Course))
    return result.scalars().all()

# --- Subject ---
@app.post("/subjects", response_model=schemas.SubjectResponse)
async def create_subject(
    subject: schemas.SubjectCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(db_instance.get_session)
):
    new_subject = models.Subject(**subject.model_dump())
    new_subject.created_by = user.id
    new_subject.update_hash()
    
    db.add(new_subject)
    await db.commit()
    await db.refresh(new_subject)
    
    return new_subject

# --- Attendance (Critical: Links Student UUID) ---
@app.post("/attendance", response_model=schemas.AttendanceResponse)
async def mark_attendance(
    attendance: schemas.AttendanceCreate,
    user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(db_instance.get_session)
):
    # In a real microservice mesh, we might verify student_id exists by calling Student Service here.
    # For now, we trust the ID provided (Soft Link).
    
    new_attendance = models.Attendance(**attendance.model_dump())
    new_attendance.created_by = user.id
    new_attendance.update_hash()
    
    db.add(new_attendance)
    await db.commit()
    await db.refresh(new_attendance)
    
    return new_attendance