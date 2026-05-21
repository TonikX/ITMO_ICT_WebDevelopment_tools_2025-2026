import os
from collections.abc import AsyncGenerator
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def _async_database_url() -> str:
    url = os.getenv(
        "DB_URL",
        "postgresql+asyncpg://postgres:123@localhost/teamfinder_db",
    )
    if url.startswith("postgresql://"):
        return url.replace("postgresql://", "postgresql+asyncpg://", 1)
    return url


db_url = _async_database_url()
engine = create_async_engine(db_url, echo=True)


async def init_db() -> None:
    import parser_service.models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSession(engine) as session:
        yield session
