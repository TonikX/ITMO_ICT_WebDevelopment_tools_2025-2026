from ..models import Budget
from .base import BaseRepository


class BudgetRepository(BaseRepository[Budget]):
    model = Budget
