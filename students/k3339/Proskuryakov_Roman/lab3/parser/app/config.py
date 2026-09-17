from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"


class Settings(BaseSettings):
    """Настройки сервиса-парсера. Про базу данных он не знает ничего."""

    model_config = SettingsConfigDict(env_file=ENV_FILE, env_file_encoding="utf-8", extra="ignore")

    request_timeout: float = Field(default=15.0, gt=0)
    max_concurrency: int = Field(default=5, ge=1, le=50)
    user_agent: str = "ITMO-WebDev-Lab3-Parser/1.0 (+educational crawler)"

    title_limit: int = 500


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
