from pydantic import BaseModel
from typing import Optional, Dict, Any
from uuid import UUID
from datetime import datetime

class AuditLogCreate(BaseModel):
    actor_id: UUID
    actor_ip: Optional[str] = "0.0.0.0"
    event_type: str
    severity: str = "INFO"
    service_name: str
    target_resource: Optional[str] = None
    target_id: Optional[UUID] = None
    changes: Optional[Dict[str, Any]] = None

class AuditLogResponse(AuditLogCreate):
    id: UUID
    timestamp: datetime
    
    class Config:
        from_attributes = True