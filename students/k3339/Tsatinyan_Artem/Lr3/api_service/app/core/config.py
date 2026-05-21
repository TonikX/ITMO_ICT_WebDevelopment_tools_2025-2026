import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

DB_URL = os.getenv("DB_URL", "postgresql://postgres:postgres@localhost/bookcrossing_lab3")
SECRET_KEY = os.getenv("SECRET_KEY", "bookcrossing-lab-secret-key")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
PARSER_SERVICE_URL = os.getenv("PARSER_SERVICE_URL", "http://localhost:8001").rstrip("/")
PARSER_REQUEST_TIMEOUT_SECONDS = float(os.getenv("PARSER_REQUEST_TIMEOUT_SECONDS", "30"))
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/1")
