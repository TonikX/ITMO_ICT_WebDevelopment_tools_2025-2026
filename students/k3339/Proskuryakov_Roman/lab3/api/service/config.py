from functools import lru_cache

from pydantic import AnyHttpUrl, Field, RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.config import settings as app_settings


class ServiceSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file_encoding="utf-8", extra="ignore")

    parser_url: AnyHttpUrl = AnyHttpUrl("http://parser:8001")
    parser_timeout: float = Field(default=30.0, gt=0)

    redis_url: RedisDsn = RedisDsn("redis://redis:6379/0")

    refresh_interval_minutes: int = Field(default=60, gt=0)

    @property
    def broker_url(self) -> str:
        return str(self.redis_url)

    @property
    def sync_database_url(self) -> str:
        """Задачи Celery синхронные, поэтому им нужен psycopg2 вместо asyncpg."""
        return app_settings.sqlalchemy_url.replace("+asyncpg", "+psycopg2")


@lru_cache
def get_settings() -> ServiceSettings:
    return ServiceSettings()


settings = get_settings()
