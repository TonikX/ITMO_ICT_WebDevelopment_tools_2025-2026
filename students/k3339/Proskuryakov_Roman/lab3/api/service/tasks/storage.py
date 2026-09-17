from collections.abc import Sequence
from functools import lru_cache
from typing import Any

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.models import ParsedPage

from ..config import settings
from ..repositories import columns


@lru_cache
def sync_engine() -> Engine:
    # pool_pre_ping спасает от «протухших» соединений: воркер живёт долго и
    # между задачами может простаивать дольше, чем PostgreSQL держит сессию.
    return create_engine(settings.sync_database_url, pool_pre_ping=True)


@lru_cache
def session_factory() -> sessionmaker[Session]:
    return sessionmaker(sync_engine(), expire_on_commit=False)


def save_pages(results: Sequence[dict[str, Any]]) -> list[dict[str, Any]]:
    """Сохраняет ответы парсера одной транзакцией и возвращает их с проставленными id."""
    with session_factory()() as session:
        rows = [ParsedPage(**columns(item)) for item in results]
        session.add_all(rows)
        session.commit()
        # id приводим к строке: результат задачи уезжает в backend через JSON,
        # а UUID штатным сериализатором Celery не кодируется.
        return [{"id": str(row.id), "url": row.url, "title": row.title} for row in rows]
