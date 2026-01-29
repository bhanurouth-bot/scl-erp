import httpx
import asyncio
from datetime import datetime
from uuid import UUID

AUDIT_SERVICE_URL = "http://localhost:8011/logs"

class AuditLogger:
    """
    Fire-and-forget logger.
    Sends logs to the Audit Service without blocking the main request.
    """
    @staticmethod
    async def log(
        actor_id: UUID,
        event_type: str,
        service_name: str,
        target_resource: str,
        target_id: UUID = None,
        changes: dict = None,
        severity: str = "INFO",
        ip_address: str = "0.0.0.0"
    ):
        payload = {
            "actor_id": str(actor_id),
            "actor_ip": ip_address,
            "event_type": event_type,
            "severity": severity,
            "service_name": service_name,
            "target_resource": target_resource,
            "target_id": str(target_id) if target_id else None,
            "changes": changes or {}
        }

        # Run in background so we don't wait for the response
        asyncio.create_task(AuditLogger._send_log(payload))

    @staticmethod
    async def _send_log(payload: dict):
        try:
            async with httpx.AsyncClient() as client:
                await client.post(AUDIT_SERVICE_URL, json=payload, timeout=2.0)
        except Exception as e:
            # If Audit is down, print to console as fallback (don't crash app)
            print(f"⚠️ AUDIT FAILURE: Could not send log. Error: {e}")