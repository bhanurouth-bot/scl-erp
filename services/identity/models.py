from sqlalchemy import Column, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from common.security_base import SecurityBase

# 1. Identity (The Entity)
class Identity(SecurityBase):
    __tablename__ = "identities"
    
    type = Column(String) # "human", "service_account", "bot"
    status = Column(String, default="active") # "active", "suspended", "banned"
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    
    # Relationships
    credentials = relationship("AuthCredential", back_populates="identity")
    profile = relationship("IdentityProfile", uselist=False, back_populates="identity")

# 2. Identity Profile (PII Data - Separated for Privacy)
class IdentityProfile(SecurityBase):
    __tablename__ = "identity_profiles"
    
    identity_id = Column(UUID(as_uuid=True), ForeignKey("identities.id"), nullable=False)
    first_name = Column(String)
    last_name = Column(String)
    phone_number = Column(String, nullable=True)
    
    identity = relationship("Identity", back_populates="profile")

# 3. Credentials (Authentication Factors)
class AuthCredential(SecurityBase):
    __tablename__ = "auth_credentials"
    
    identity_id = Column(UUID(as_uuid=True), ForeignKey("identities.id"), nullable=False)
    type = Column(String, default="password") # "password", "totp", "webauthn"
    
    # Secrets
    password_hash = Column(String, nullable=True)
    
    # Security Features
    is_mfa_enabled = Column(Boolean, default=False)
    failed_login_attempts = Column(String, default="0") # Should be Int in prod
    last_login_at = Column(String, nullable=True)
    
    identity = relationship("Identity", back_populates="credentials")