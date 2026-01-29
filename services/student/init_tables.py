import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

import asyncio
from common.database import Database
from services.student import models  # This registers the 'students_v2' table
from common.security_base import SecurityBase # This holds the metadata

async def init_models():
    print("⏳ Connecting to student_db...")
    db = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/student_db")
    
    # DEBUG: Print tables found to ensure StudentV2 is registered
    print(f"🧐 Found tables to create: {list(SecurityBase.metadata.tables.keys())}")

    async with db.engine.begin() as conn:
        # We use SecurityBase.metadata because all new models inherit from it
        await conn.run_sync(SecurityBase.metadata.create_all)
    
    print("✅ Tables created successfully in student_db!")

if __name__ == "__main__":
    asyncio.run(init_models())