from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker
from sqlalchemy.pool import StaticPool

from time_manager_lab3.infra.config import settings

connect_args = {"check_same_thread": False} if settings.database_url.startswith("sqlite") else {}
engine_kwargs = {"poolclass": StaticPool} if settings.database_url == "sqlite:///:memory:" else {}
engine = create_engine(settings.database_url, connect_args=connect_args, **engine_kwargs)
SessionFactory = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


def create_schema() -> None:
    Base.metadata.create_all(bind=engine)


def drop_schema() -> None:
    Base.metadata.drop_all(bind=engine)


def get_session() -> Generator[Session]:
    session = SessionFactory()
    try:
        yield session
    finally:
        session.close()
