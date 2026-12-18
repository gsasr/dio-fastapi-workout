import os
from collections.abc import AsyncIterator

from sqlalchemy import URL
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine


database_url = URL.create(
    'postgresql+asyncpg',
    username=os.getenv('WORKOUT_DB_USER', 'workout'),
    password=os.getenv('WORKOUT_DB_PASSWORD', 'workout_local'),
    host=os.getenv('WORKOUT_DB_HOST', 'db'),
    port=int(os.getenv('WORKOUT_DB_PORT', '5432')),
    database=os.getenv('WORKOUT_DB_NAME', 'workout'),
)
engine = create_async_engine(database_url, pool_pre_ping=True)
session_factory = async_sessionmaker(engine, expire_on_commit=False)


async def get_session() -> AsyncIterator[AsyncSession]:
    async with session_factory() as session:
        yield session
