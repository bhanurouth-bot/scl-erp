import sys, os
sys.path.append(os.getcwd())
import asyncio
from common.database import Database
from services.audit import models

async def init_models():
    print("⏳ Connecting to audit_db...")
    db = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/audit_db")
    async with db.engine.begin() as conn:
        await conn.run_sync(models.SecurityBase.metadata.create_all)
    print("✅ Tables created in audit_db!")

if __name__ == "__main__":
    asyncio.run(init_models())