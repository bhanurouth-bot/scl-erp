import asyncio
from common.database import Database, Base
from services.auth.models import User

async def init_models():
    db = Database("postgresql+asyncpg://postgres:nandini@localhost:5433/auth_db")
    async with db.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created in auth_db!")

if __name__ == "__main__":
    asyncio.run(init_models())