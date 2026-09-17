from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from ..models import Transaction
from ..schemas.transaction import TransactionCreate, TransactionUpdate
from .base import BaseRepository
from .tag import TagRepository


class TransactionRepository(BaseRepository[Transaction]):
    model = Transaction

    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session)
        self.tags = TagRepository(session)

    async def create_for_user(self, data: TransactionCreate, user_id: UUID) -> Transaction:
        payload = data.model_dump(exclude={"tag_ids"})
        tags = await self.tags.resolve(data.tag_ids)
        return await self.save(Transaction(**payload, user_id=user_id, tags=tags))

    async def apply_update(self, instance: Transaction, data: TransactionUpdate) -> Transaction:
        values = data.model_dump(exclude_unset=True)
        if "tag_ids" in values:
            instance.tags = await self.tags.resolve(values.pop("tag_ids") or [])
        return await self.update(instance, **values)
