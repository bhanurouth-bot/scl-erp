from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from common.database import Database
from services.identity import models, schemas
# We reuse the security utils from the previous auth service
from services.auth import security 

app = FastAPI(title="Identity Service (IdP)")

# Note: We use the 'identity_db' now
db_instance = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/identity_db")

@app.post("/register", response_model=schemas.IdentityResponse)
async def register_identity(
    user_data: schemas.IdentityCreate, 
    db: AsyncSession = Depends(db_instance.get_session)
):
    # 1. Check for duplicates
    result = await db.execute(select(models.Identity).where(models.Identity.username == user_data.username))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Username already taken")

    # 2. Create Identity (WHO)
    new_identity = models.Identity(
        type="human",
        status="active",
        username=user_data.username,
        email=user_data.email
    )
    new_identity.update_hash() # Tamper Protection

    # 3. Create Profile (PII)
    new_profile = models.IdentityProfile(
        first_name=user_data.first_name,
        last_name=user_data.last_name
    )
    new_profile.update_hash()

    # 4. Create Credential (HOW)
    hashed_pw = security.get_password_hash(user_data.password)
    new_credential = models.AuthCredential(
        type="password",
        password_hash=hashed_pw,
        is_mfa_enabled=False
    )
    new_credential.update_hash()

    # Link relationships
    new_identity.profile = new_profile
    new_identity.credentials.append(new_credential)

    db.add(new_identity)
    await db.commit()
    await db.refresh(new_identity)
    return new_identity

@app.post("/token", response_model=schemas.TokenResponse)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: AsyncSession = Depends(db_instance.get_session)
):
    # Eager load credentials to check password
    result = await db.execute(
        select(models.Identity)
        .options(selectinload(models.Identity.credentials))
        .where(models.Identity.username == form_data.username)
    )
    identity = result.scalars().first()

    if not identity:
        raise HTTPException(status_code=400, detail="Invalid credentials")

    # Verify Password against the Password Credential
    # (In prod, we would filter for type='password')
    password_cred = identity.credentials[0] 
    
    if not security.verify_password(form_data.password, password_cred.password_hash):
        raise HTTPException(status_code=400, detail="Invalid credentials")

    # Issue Token
    access_token = security.create_access_token(
        data={"sub": identity.username, "uid": str(identity.id)}
    )
    return {"access_token": access_token, "token_type": "bearer"}