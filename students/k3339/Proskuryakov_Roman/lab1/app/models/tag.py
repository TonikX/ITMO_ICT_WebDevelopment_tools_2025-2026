import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, IdMixin

if TYPE_CHECKING:
    from .transaction import Transaction


class TransactionTag(Base):
    """Ассоциативная сущность m2m."""

    __tablename__ = "transaction_tag"

    transaction_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("transaction.id", ondelete="CASCADE"), primary_key=True
    )
    tag_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("tag.id", ondelete="CASCADE"), primary_key=True
    )
    added_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )


class Tag(IdMixin, Base):
    __tablename__ = "tag"

    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True, index=True)

    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="tags", secondary="transaction_tag", lazy="selectin"
    )
