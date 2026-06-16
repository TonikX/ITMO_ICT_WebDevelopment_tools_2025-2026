import asyncio
from logging.config import fileConfig
import os
from dotenv import load_dotenv

from sqlalchemy import pool
from sqlalchemy.ext.asyncio import create_async_engine # Используем прямой метод
from alembic import context
from sqlmodel import SQLModel

# Импортируем модели, чтобы Alembic их увидел
from app.models.users import User, TeamUserLink
from app.models.teams import Team
from app.models.hackathons import Hackathon, Task, Submission
from app.models.parser import ParsedPage

# Загружаем переменные окружения
load_dotenv()

# Объект конфигурации Alembic
config = context.config

# Настройка логирования
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Метаданные моделей SQLModel
target_metadata = SQLModel.metadata

def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()

async def run_async_migrations() -> None:
    """Создаем движок напрямую из URL переменной окружения."""
    
    # Получаем URL из системы (Docker или .env)
    database_url = os.getenv("DATABASE_URL")
    
    if not database_url:
        raise ValueError("DATABASE_URL не найден в переменных окружения")

    # Создаем асинхронный движок напрямую, БЕЗ обращения к alembic.ini
    connectable = create_async_engine(
        database_url,
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()

def run_migrations_offline() -> None:
    """Для запуска в оффлайн режиме."""
    url = os.getenv("DATABASE_URL")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()

def run_migrations_online() -> None:
    """Запуск миграций в онлайн режиме."""
    asyncio.run(run_async_migrations())

if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()