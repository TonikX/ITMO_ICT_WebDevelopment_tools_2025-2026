from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Personal Finance API"
    app_version: str = "1.0.0"
    database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/finance_tracker",
        alias="DATABASE_URL",
    )
    jwt_secret_key: str = Field(alias="JWT_SECRET_KEY", min_length=32)
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_expire_minutes: int = Field(default=60, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    parser_service_url: str = Field(default="http://localhost:8001", alias="PARSER_SERVICE_URL")
    celery_broker_url: str = Field(default="redis://localhost:6379/0", alias="CELERY_BROKER_URL")
    celery_result_backend: str = Field(default="redis://localhost:6379/1", alias="CELERY_RESULT_BACKEND")


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
