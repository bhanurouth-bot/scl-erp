import sys, os
sys.path.append(os.getcwd())
import asyncio
from common.database import Database
from services.exam import models # Registers exam tables
from common.security_base import SecurityBase

async def init_models():
    print("⏳ Connecting to exam_db...")
    db = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/exam_db")
    print(f"🧐 Found tables: {list(SecurityBase.metadata.tables.keys())}")
    async with db.engine.begin() as conn:
        await conn.run_sync(SecurityBase.metadata.create_all)
    print("✅ Tables created in exam_db!")

if __name__ == "__main__":
    asyncio.run(init_models())