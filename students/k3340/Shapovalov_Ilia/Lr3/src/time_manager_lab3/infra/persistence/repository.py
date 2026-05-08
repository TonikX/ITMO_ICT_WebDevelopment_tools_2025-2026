from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.orm import Session

from time_manager_lab3.domain.models import ParsedPage
from time_manager_lab3.infra.persistence.models import ParsedPageOrm


class ParsedPageRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def save(self, page: ParsedPage) -> ParsedPage:
        row = ParsedPageOrm(
            url=page.url,
            title=page.title,
            source=page.source,
            status=page.status,
            error=page.error,
        )
        self.session.add(row)
        self.session.commit()
        return page

    def list_recent(self, limit: int = 20) -> Sequence[ParsedPageOrm]:
        statement = select(ParsedPageOrm).order_by(ParsedPageOrm.id.desc()).limit(limit)
        return self.session.scalars(statement).all()
