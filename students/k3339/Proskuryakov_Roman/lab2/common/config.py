from functools import lru_cache
from pathlib import Path

from pydantic import PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Settings(BaseSettings):
    """Настройки парсера"""
    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    database_url: PostgresDsn
    db_echo: bool = False

    request_timeout: float = 15.0
    user_agent: str = "WebDev User-Agent"

    @property
    def async_url(self) -> str:
        """Для asyncio: SQLAlchemy + asyncpg."""
        return str(self.database_url)

    @property
    def sync_url(self) -> str:
        """Для threading/multiprocessing."""
        return self.async_url.replace("+asyncpg", "+psycopg2")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
