from typing import Any

from sqlalchemy import select

from app.models import ParsedPage
from app.repositories import BaseRepository


class ParsedPageRepository(BaseRepository[ParsedPage]):
    model = ParsedPage

    async def recent(self, *, offset: int = 0, limit: int = 50) -> list[ParsedPage]:
        query = (
            select(ParsedPage)
            .order_by(ParsedPage.fetched_at.desc(), ParsedPage.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return list((await self.session.scalars(query)).all())

    async def save_result(self, payload: dict[str, Any]) -> ParsedPage:
        return await self.create(**columns(payload))


def columns(payload: dict[str, Any]) -> dict[str, Any]:
    return {
        "url": payload["url"],
        "title": payload["title"],
        "description": payload.get("description"),
        "status_code": payload.get("status_code"),
    }
