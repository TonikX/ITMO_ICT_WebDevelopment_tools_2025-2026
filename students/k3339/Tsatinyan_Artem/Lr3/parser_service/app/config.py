from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

DB_URL = os.getenv("DB_URL", "postgresql://postgres:postgres@localhost/bookcrossing_lab3")
REQUEST_TIMEOUT_SECONDS = float(os.getenv("PARSER_REQUEST_TIMEOUT_SECONDS", "30"))
HTTP_HEADERS = {
    "User-Agent": "ITMO-WebDevelopment-Lr3/1.0 (+https://github.com/Ezhidzee)",
}
