from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import settings

engine = create_async_engine(settings.database_url, echo=True)


async def get_session():
    async with AsyncSession(engine, expire_on_commit=False) as session:
        yield session
