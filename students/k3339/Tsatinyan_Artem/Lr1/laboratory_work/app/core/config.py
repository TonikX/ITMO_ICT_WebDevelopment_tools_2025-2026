import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

DB_URL = os.getenv("DB_URL", "postgresql://postgres:postgres@localhost/bookcrossing_lab1")
SECRET_KEY = os.getenv("SECRET_KEY", "bookcrossing-lab-secret-key")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
