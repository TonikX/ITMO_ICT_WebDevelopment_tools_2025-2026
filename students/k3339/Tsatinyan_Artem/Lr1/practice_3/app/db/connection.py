import os
from pathlib import Path

from dotenv import load_dotenv
from sqlmodel import Session, create_engine

BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env")

DATABASE_URL = os.getenv("DB_URL", "postgresql://postgres:postgres@localhost/bookcrossing_practice_3")

engine = create_engine(DATABASE_URL, echo=True)


def get_session():
    with Session(engine) as session:
        yield session
