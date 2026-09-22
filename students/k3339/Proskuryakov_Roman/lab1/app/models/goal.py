from datetime import date as date_type

from sqlalchemy import Date, Float, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base, CreatedAtMixin, IdMixin, OwnedByUserMixin
from .user import User


class Goal(IdMixin, CreatedAtMixin, OwnedByUserMixin, Base):
    """Финансовая цель: сколько нужно накопить и сколько уже накоплено."""

    __tablename__ = "goal"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    target_amount: Mapped[float] = mapped_column(Float, nullable=False)
    current_amount: Mapped[float] = mapped_column(Float, nullable=False, default=0.0)
    deadline: Mapped[date_type | None] = mapped_column(Date, nullable=True)

    user: Mapped[User] = relationship(back_populates="goals", lazy="selectin")
