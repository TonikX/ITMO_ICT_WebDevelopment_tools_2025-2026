from collections.abc import Sequence
from uuid import UUID

from sqlalchemy import select

from ..core.exceptions import ConflictError
from ..models import Tag
from .base import BaseRepository


class TagRepository(BaseRepository[Tag]):
    model = Tag

    async def resolve(self, tag_ids: Sequence[UUID]) -> list[Tag]:
        """id -> объекты Tag, если хоть один id неизвестен, связку не строим вовсе."""
        if not tag_ids:
            return []

        tags = list((await self.session.scalars(select(Tag).where(Tag.id.in_(tag_ids)))).all())
        missing = sorted(str(tag_id) for tag_id in set(tag_ids) - {tag.id for tag in tags})
        if missing:
            raise ConflictError(f"Unknown tag ids: {missing}")
        return tags
