from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from time_manager_lab2.domain.models import ParsedPage
from time_manager_lab2.infra.persistence.models import ParsedPageOrm


class ParsedPageRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save_many(self, pages: Sequence[ParsedPage]) -> int:
        rows = [
            ParsedPageOrm(
                url=page.url,
                title=page.title,
                approach=page.approach.value,
                status=page.status,
                error=page.error,
            )
            for page in pages
        ]
        self.session.add_all(rows)
        self.session.commit()
        return len(rows)

    def list_recent(self, limit: int = 20) -> list[ParsedPageOrm]:
        statement = select(ParsedPageOrm).order_by(ParsedPageOrm.id.desc()).limit(limit)
        return list(self.session.scalars(statement).all())
