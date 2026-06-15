import os

from dotenv import load_dotenv
from sqlmodel import Session, SQLModel, create_engine
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

load_dotenv()

db_url = os.getenv("DB_ADMIN")
db_async_url = os.getenv("DB_ADMIN_ASYNC")

if not db_url:
    raise RuntimeError("Не найдена переменная DB_ADMIN в .env")

if not db_async_url:
    db_async_url = db_url.replace("postgresql://", "postgresql+asyncpg://", 1)


# Обычное синхронное подключение
engine = create_engine(db_url, echo=True)


# Асинхронное подключение
async_engine = create_async_engine(db_async_url, echo=True)

AsyncSessionLocal = async_sessionmaker(
    async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)


def init_db():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session


async def get_async_session():
    async with AsyncSessionLocal() as session:
        yield session