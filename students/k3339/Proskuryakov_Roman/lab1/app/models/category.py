from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, IdMixin
from .enums import TransactionType

if TYPE_CHECKING:
    from .budget import Budget
    from .transaction import Transaction


class Category(IdMixin, Base):
    """Справочник категорий, общий для всех пользователей."""

    __tablename__ = "category"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[TransactionType] = mapped_column(String(50), nullable=False)

    transactions: Mapped[list["Transaction"]] = relationship(
        back_populates="category", lazy="selectin"
    )
    budgets: Mapped[list["Budget"]] = relationship(back_populates="category", lazy="selectin")
