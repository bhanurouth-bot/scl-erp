from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
import os

class Database:
    def __init__(self, database_url: str):
        # DOCKER PATCH: If running in Docker, swap localhost -> institute_db
        if os.getenv("IS_DOCKER") == "true":
            # Replace localhost:5433 with institute_db:5432
            database_url = database_url.replace("localhost:5433", "institute_db:5432")
        
        self.engine = create_async_engine(database_url, echo=True)
        self.session_maker = sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )

    async def get_session(self):
        async with self.session_maker() as session:
            yield session