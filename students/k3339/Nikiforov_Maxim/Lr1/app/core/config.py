from dataclasses import dataclass
from functools import lru_cache
import os


@dataclass(frozen=True, slots=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "Personal Finance API")
    database_url: str = os.getenv(
        "DATABASE_URL",
        "postgresql+psycopg://finance:finance@localhost:5432/finance",
    )
    jwt_secret: str | None = os.getenv("JWT_SECRET")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))


@lru_cache
def get_settings() -> Settings:
    return Settings()
