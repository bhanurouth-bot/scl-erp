import sys, os
sys.path.append(os.getcwd())
import asyncio
from common.database import Database
from services.finance import models # Registers finance tables
from common.security_base import SecurityBase

async def init_models():
    print("⏳ Connecting to finance_db...")
    db = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/finance_db")
    print(f"🧐 Found tables: {list(SecurityBase.metadata.tables.keys())}")
    async with db.engine.begin() as conn:
        await conn.run_sync(SecurityBase.metadata.create_all)
    print("✅ Tables created in finance_db!")

if __name__ == "__main__":
    asyncio.run(init_models())