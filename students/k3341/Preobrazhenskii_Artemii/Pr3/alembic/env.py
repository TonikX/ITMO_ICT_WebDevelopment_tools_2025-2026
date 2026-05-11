import os

import app.models  # noqa: F401
from alembic import context
from app.connection import engine
from dotenv import load_dotenv
from sqlmodel import SQLModel

config = context.config

target_metadata = SQLModel.metadata

load_dotenv()
db_url = os.environ.get("DB_ADMIN")
if not db_url:
    raise RuntimeError("DB_ADMIN is not set")
config.set_main_option("sqlalchemy.url", db_url)


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
