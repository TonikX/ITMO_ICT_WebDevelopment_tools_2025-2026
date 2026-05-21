from sqlmodel import Session, SQLModel, create_engine


DATABASE_URL = "postgresql://postgres:postgres@localhost/bookcrossing_practice_2"

engine = create_engine(DATABASE_URL, echo=True)


def init_db() -> None:
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
