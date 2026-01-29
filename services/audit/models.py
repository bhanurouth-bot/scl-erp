from sqlalchemy import Column, String, Integer, DateTime, func
from sqlalchemy.dialects.postgresql import UUID, JSONB
from common.security_base import SecurityBase

class AuditLog(SecurityBase):
    __tablename__ = "audit_logs"

    # WHO
    actor_id = Column(UUID(as_uuid=True), index=True, nullable=False) # User ID
    actor_ip = Column(String, nullable=True)
    
    # WHAT
    event_type = Column(String, index=True) # e.g. "GRADE_CHANGE", "LOGIN_SUCCESS"
    severity = Column(String) # "INFO", "WARNING", "CRITICAL"
    
    # WHERE
    service_name = Column(String) # "exam-service"
    target_resource = Column(String) # "results_table"
    target_id = Column(UUID(as_uuid=True), nullable=True) # ID of the row changed

    # THE EVIDENCE (Diff)
    # Stores: { "old_grade": "B", "new_grade": "A+" }
    changes = Column(JSONB, nullable=True)
    
    # METADATA
    timestamp = Column(DateTime(timezone=True), server_default=func.now())