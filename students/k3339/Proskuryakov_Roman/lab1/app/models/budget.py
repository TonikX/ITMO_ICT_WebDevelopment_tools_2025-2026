import uuid

from sqlalchemy import Float, ForeignKey, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, CreatedAtMixin, IdMixin, OwnedByUserMixin
from .category import Category
from .enums import PeriodType
from .user import User


class Budget(IdMixin, CreatedAtMixin, OwnedByUserMixin, Base):
    """Лимит трат пользователя по конкретной категории на выбранный период."""

    __tablename__ = "budget"

    limit_amount: Mapped[float] = mapped_column(Float, nullable=False)
    period: Mapped[PeriodType] = mapped_column(String(50), nullable=False)

    category_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("category.id"), nullable=False
    )

    user: Mapped[User] = relationship(back_populates="budgets", lazy="selectin")
    category: Mapped[Category] = relationship(back_populates="budgets", lazy="selectin")
