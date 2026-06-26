import os
from datetime import datetime, timezone
from typing import Optional

from dotenv import load_dotenv
from sqlmodel import Field, Session, SQLModel, create_engine

load_dotenv()

# Используется та же база данных, что и в ЛР1 (таблицы ЛР1 не изменяются).
DB_URL = os.getenv("DB_URL", "postgresql://voki@localhost/finance_db")

engine = create_engine(DB_URL, echo=False)


class ParsedPage(SQLModel, table=True):
    """Новая таблица ЛР2 для сохранения результатов парсинга."""

    __tablename__ = "parsedpage"

    id: Optional[int] = Field(default=None, primary_key=True)
    url: str
    title: str
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


def init_db() -> None:
    """Создать таблицу ParsedPage (на случай запуска без миграций)."""
    SQLModel.metadata.create_all(engine, tables=[ParsedPage.__table__])


def get_session() -> Session:
    return Session(engine)
