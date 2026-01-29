import sys
import os

# Add the project root to the python path so we can import 'common'
sys.path.append(os.getcwd())

import asyncio
from common.database import Database
from services.identity import models  # Import models so they are registered with Base

async def init_models():
    print("⏳ Connecting to identity_db...")
    # Connect to the NEW identity_db on port 5433
    db = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/identity_db")
    
    async with db.engine.begin() as conn:
        # This creates the tables defined in models.py (Identity, AuthCredential, etc.)
        await conn.run_sync(models.SecurityBase.metadata.create_all)
    
    print("✅ Tables created successfully in identity_db!")

if __name__ == "__main__":
    try:
        asyncio.run(init_models())
    except Exception as e:
        print(f"❌ Error creating tables: {e}")