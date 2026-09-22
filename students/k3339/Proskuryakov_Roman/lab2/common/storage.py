from functools import lru_cache
from uuid import UUID

from sqlalchemy import Engine, create_engine
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import Session, sessionmaker

from .config import settings
from .pages import PageData
from .schema import ParsedPage


@lru_cache
def sync_engine() -> Engine:
    return create_engine(settings.sync_url, echo=settings.db_echo, pool_pre_ping=True)


@lru_cache
def sync_session_factory() -> sessionmaker[Session]:
    return sessionmaker(sync_engine(), expire_on_commit=False)


@lru_cache
def async_engine() -> AsyncEngine:
    return create_async_engine(settings.async_url, echo=settings.db_echo)


@lru_cache
def async_session_factory() -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(async_engine(), expire_on_commit=False)


def _to_row(page: PageData) -> ParsedPage:
    return ParsedPage(
        url=page.url, title=page.title, description=page.description, status_code=page.status_code
    )


def save_sync(page: PageData) -> UUID:
    """Записывает страницу и возвращает её id."""
    with sync_session_factory()() as session:
        row = _to_row(page)
        session.add(row)
        session.commit()
        return row.id


async def save_async(page: PageData) -> UUID:
    async with async_session_factory()() as session:
        row = _to_row(page)
        session.add(row)
        await session.commit()
        return row.id


async def dispose_async() -> None:
    await async_engine().dispose()
