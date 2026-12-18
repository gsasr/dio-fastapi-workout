import asyncio

from alembic import context

from workout.database import database_url, engine
from workout.models import Base


def migrar(connection=None):
    if connection is None:
        context.configure(url=database_url, target_metadata=Base.metadata, literal_binds=True)
    else:
        context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


async def migrar_online():
    try:
        async with engine.connect() as connection:
            await connection.run_sync(migrar)
    finally:
        await engine.dispose()


if context.is_offline_mode():
    migrar()
else:
    asyncio.run(migrar_online())
