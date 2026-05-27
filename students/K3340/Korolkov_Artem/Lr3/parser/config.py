import os

from dotenv import load_dotenv

load_dotenv(override=True)

DB_URL = os.getenv("DB_URL", "postgresql://postgres:123@localhost/time_manager_db")
