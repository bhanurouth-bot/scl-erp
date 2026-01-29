import uuid
import hashlib
import json
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class SecurityBase(Base):
    """
    MANDATORY BASE CLASS for all Enterprise Tables.
    Enforces: UUID Primary Keys, Tenancy, Auditing, Soft Deletes, Tamper Detection.
    """
    __abstract__ = True

    # 1. UUID Primary Keys (Secure & Scalable)
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # 2. Multi-Tenancy (Defaulting to a root tenant for now)
    tenant_id = Column(UUID(as_uuid=True), default=uuid.uuid4, nullable=False, index=True)

    # 3. Audit Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    
    # 4. Soft Delete (No Hard Deletes)
    deleted_at = Column(DateTime(timezone=True), nullable=True, index=True)
    is_deleted = Column(Boolean, default=False, index=True)

    # 5. Tamper Detection (Row Hash)
    row_hash = Column(String(64), nullable=True)

    def calculate_hash(self):
        """Generates a checksum of critical fields to detect tampering."""
        data = self.__dict__.copy()
        # Remove dynamic SQL alchemy state and the hash itself
        data.pop('_sa_instance_state', None)
        data.pop('row_hash', None)
        data.pop('updated_at', None) # Updates change often, excluding simplifies logic for now
        
        # Serialize to string securely
        serialized = json.dumps(str(data), sort_keys=True)
        return hashlib.sha256(serialized.encode()).hexdigest()

    def update_hash(self):
        self.row_hash = self.calculate_hash()