import os
from dotenv import load_dotenv

# Local .env must override potentially broken global variables.
load_dotenv(override=True)

DB_URL = os.getenv("DB_URL", "postgresql://postgres:123@localhost/time_manager_db")
PARSER_URL = os.getenv("PARSER_URL", "http://localhost:8001")
CELERY_BROKER_URL = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_RESULT_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0")
JWT_SECRET = os.getenv("JWT_SECRET", "change_me")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
