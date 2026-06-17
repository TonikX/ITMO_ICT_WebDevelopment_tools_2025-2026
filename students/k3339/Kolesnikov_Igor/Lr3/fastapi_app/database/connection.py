"""Подключение к PostgreSQL и модель ParsedPage (общая для всех сервисов ЛР3)."""
import os
import time
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.exc import OperationalError
from sqlmodel import Field, Session, SQLModel, create_engine

DB_URL = os.getenv(
    "DB_URL", "postgresql://postgres:postgres@postgres:5432/lab_db"
)

engine = create_engine(DB_URL, echo=False)


class ParsedPage(SQLModel, table=True):
    """Результат парсинга страницы (как в ЛР2)."""

    __tablename__ = "parsedpage"

    id: Optional[int] = Field(default=None, primary_key=True)
    url: str
    title: str
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


def init_db(retries: int = 10, delay: float = 2.0) -> None:
    """Создаёт таблицы, дожидаясь готовности БД (контейнер поднимается не сразу)."""
    for attempt in range(1, retries + 1):
        try:
            SQLModel.metadata.create_all(engine)
            return
        except OperationalError:
            if attempt == retries:
                raise
            time.sleep(delay)


def get_session() -> Session:
    return Session(engine)
