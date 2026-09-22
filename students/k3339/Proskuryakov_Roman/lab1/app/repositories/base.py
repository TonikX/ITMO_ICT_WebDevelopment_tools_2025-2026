from collections.abc import Sequence
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.exceptions import ConflictError
from ..models.base import Base


class BaseRepository[ModelT: Base]:
    """Базовая обёртка над сессией с набором стандартных методов."""

    model: type[ModelT]

    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get(self, record_id: UUID) -> ModelT | None:
        return await self.session.get(self.model, record_id)

    async def list(self, *, offset: int = 0, limit: int = 100, **filters: Any) -> Sequence[ModelT]:
        query = (
            select(self.model)
            .filter_by(**filters)
            .order_by(self.model.id)
            .offset(offset)
            .limit(limit)
        )
        return (await self.session.scalars(query)).all()

    async def create(self, **values: Any) -> ModelT:
        return await self.save(self.model(**values))

    async def update(self, instance: ModelT, **values: Any) -> ModelT:
        for field, value in values.items():
            setattr(instance, field, value)
        return await self.save(instance)

    async def delete(self, instance: ModelT) -> None:
        await self.session.delete(instance)
        await self.commit()

    async def save(self, instance: ModelT) -> ModelT:
        self.session.add(instance)
        await self.commit()
        await self.session.refresh(instance)
        return instance

    async def commit(self) -> None:
        try:
            await self.session.commit()
        except IntegrityError as exc:
            await self.session.rollback()
            raise ConflictError() from exc
