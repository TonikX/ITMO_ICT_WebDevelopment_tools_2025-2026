from sqlalchemy.orm import Session

from time_manager.domain.ports import TimeManagerRepository, UserRepository
from time_manager.infra.persistence.repositories import SqlAlchemyTimeManagerRepository, SqlAlchemyUserRepository


class SqlAlchemyUnitOfWork:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.users: UserRepository = SqlAlchemyUserRepository(session)
        self.time_manager: TimeManagerRepository = SqlAlchemyTimeManagerRepository(session)

    def commit(self) -> None:
        self.session.commit()

    def refresh(self, obj: object) -> None:
        self.session.refresh(obj)
