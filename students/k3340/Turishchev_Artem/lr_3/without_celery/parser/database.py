import os

from sqlmodel import create_engine


DATABASE_URL = os.getenv(
    "DB_ADMIN",
    "postgresql://postgres:postgres@postgres:5432/hackathon_db",
)

engine = create_engine(DATABASE_URL, echo=True)
