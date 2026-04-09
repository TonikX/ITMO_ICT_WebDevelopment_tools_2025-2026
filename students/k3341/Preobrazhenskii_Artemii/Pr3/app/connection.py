import os

from dotenv import load_dotenv
from sqlmodel import Session, SQLModel, create_engine

load_dotenv()
db_url = os.environ.get("DB_ADMIN", "postgresql://postgres:123@localhost/warriors_db")
_connect_args = {}
if db_url.startswith("sqlite"):
    _connect_args["check_same_thread"] = False
engine = create_engine(db_url, echo=True, connect_args=_connect_args)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
