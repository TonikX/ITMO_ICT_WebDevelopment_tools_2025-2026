from ..models import Goal
from .base import BaseRepository


class GoalRepository(BaseRepository[Goal]):
    model = Goal
