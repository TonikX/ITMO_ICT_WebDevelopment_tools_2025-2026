import os

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL: str = os.getenv(
    "DATABASE_URL", "postgresql://postgres:123@localhost/travelmates_db"
)
SECRET_KEY: str = os.getenv("SECRET_KEY", "super-secret-change-me")
ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
PASSWORD_RESET_CODE: str = os.getenv("PASSWORD_RESET_CODE", "12345")
