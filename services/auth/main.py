# services/auth/main.py

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm  # <--- 1. ADD THIS IMPORT
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from common.database import Database
from services.auth import models, schemas, security

app = FastAPI(title="Auth Service")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db_instance = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/auth_db")

@app.post("/register", response_model=schemas.UserResponse)
async def register(user: schemas.UserCreate, db: AsyncSession = Depends(db_instance.get_session)):
    # ... (Keep this function exactly the same) ...
    result = await db.execute(select(models.User).where(models.User.username == user.username))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Username already registered")

    hashed_pw = security.get_password_hash(user.password)
    new_user = models.User(
        username=user.username,
        email=user.email,
        institute_id=user.institute_id,
        password_hash=hashed_pw
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user

# --- 2. UPDATE THIS FUNCTION ---
@app.post("/login", response_model=schemas.Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),  # <--- CHANGED THIS LINE
    db: AsyncSession = Depends(db_instance.get_session)
):
    # logic remains similar, but form_data is now a Form object
    result = await db.execute(select(models.User).where(models.User.username == form_data.username))
    user = result.scalars().first()

    if not user or not security.verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = security.create_access_token(
        data={"sub": user.username, "role": "admin"}
    )
    return {"access_token": access_token, "token_type": "bearer"}