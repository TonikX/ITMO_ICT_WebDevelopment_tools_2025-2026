from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
LR1_ENV_PATH = BASE_DIR.parent / "Lr1" / "laboratory_work" / ".env"

DEFAULT_DB_URL = "postgresql://postgres:postgres@localhost/bookcrossing_lab1"
DEFAULT_TIMEOUT_SECONDS = 20.0

HTTP_HEADERS = {
    "User-Agent": "ITMO-WebDevelopment-Lr2/1.0 (+https://github.com/Ezhidzee)",
}


def _load_env_file(path: Path) -> None:
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key:
            os.environ.setdefault(key, value)


for _env_path in (BASE_DIR / ".env", LR1_ENV_PATH):
    _load_env_file(_env_path)


DB_URL = os.getenv("DB_URL", DEFAULT_DB_URL)
REQUEST_TIMEOUT = float(os.getenv("LR2_REQUEST_TIMEOUT", str(DEFAULT_TIMEOUT_SECONDS)))


def asyncpg_dsn(db_url: str = DB_URL) -> str:
    return (
        db_url.replace("postgresql+psycopg2://", "postgresql://")
        .replace("postgresql+asyncpg://", "postgresql://")
        .replace("postgres://", "postgresql://")
    )

