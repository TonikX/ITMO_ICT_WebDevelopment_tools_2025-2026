import uuid
from datetime import date as date_type

from sqlalchemy import Date, Float, ForeignKey, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, CreatedAtMixin, IdMixin, OwnedByUserMixin
from .category import Category
from .tag import Tag
from .user import User


class Transaction(IdMixin, CreatedAtMixin, OwnedByUserMixin, Base):
    """Доход или расход; тип определяется категорией, к которой привязана запись."""

    __tablename__ = "transaction"

    amount: Mapped[float] = mapped_column(Float, nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    date: Mapped[date_type] = mapped_column(Date, nullable=False)

    category_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("category.id"), nullable=False
    )

    user: Mapped[User] = relationship(back_populates="transactions", lazy="selectin")
    category: Mapped[Category] = relationship(back_populates="transactions", lazy="selectin")
    tags: Mapped[list[Tag]] = relationship(
        back_populates="transactions", secondary="transaction_tag", lazy="selectin"
    )
