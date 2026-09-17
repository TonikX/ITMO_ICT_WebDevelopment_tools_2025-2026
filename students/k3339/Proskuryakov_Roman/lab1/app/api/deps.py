from collections.abc import Callable, Coroutine
from dataclasses import dataclass
from typing import Annotated, Any
from uuid import UUID

from fastapi import Depends, Path, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.database import get_session
from ..core.exceptions import NotFoundError, UnauthorizedError
from ..core.security import read_token_subject
from ..models import Budget, Category, Goal, Tag, Transaction, User
from ..repositories import (
    BaseRepository,
    BudgetRepository,
    CategoryRepository,
    GoalRepository,
    TagRepository,
    TransactionRepository,
    UserRepository,
)

SessionDep = Annotated[AsyncSession, Depends(get_session)]


def provide[RepoT: BaseRepository](repo_type: type[RepoT]) -> Callable[[AsyncSession], RepoT]:
    """Превращает класс репозитория в зависимость, связанную с сессией запроса."""

    def factory(session: SessionDep) -> RepoT:
        return repo_type(session)

    return factory


UsersDep = Annotated[UserRepository, Depends(provide(UserRepository))]
CategoriesDep = Annotated[CategoryRepository, Depends(provide(CategoryRepository))]
TagsDep = Annotated[TagRepository, Depends(provide(TagRepository))]
TransactionsDep = Annotated[TransactionRepository, Depends(provide(TransactionRepository))]
BudgetsDep = Annotated[BudgetRepository, Depends(provide(BudgetRepository))]
GoalsDep = Annotated[GoalRepository, Depends(provide(GoalRepository))]

_bearer = HTTPBearer(description="JWT из POST /auth/login")


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials, Depends(_bearer)], users: UsersDep
) -> User:
    user = await users.get(read_token_subject(credentials.credentials))
    if user is None or not user.is_active:
        raise UnauthorizedError("User is not available")
    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]

ItemId = Annotated[UUID, Path(description="Идентификатор записи (UUID)")]


@dataclass(slots=True)
class Page:
    """Общие для всех списков параметры постраничного вывода."""

    offset: Annotated[int, Query(ge=0)] = 0
    limit: Annotated[int, Query(ge=1, le=200)] = 50


PageDep = Annotated[Page, Depends()]


def owned_resource[RepoT: BaseRepository](
    repo_type: type[RepoT], label: str
) -> Callable[..., Coroutine[Any, Any, Any]]:
    """Зависимость - получение записи по id и подтверждение авторства."""

    async def dependency(item_id: ItemId, session: SessionDep, user: CurrentUserDep) -> Any:
        instance = await repo_type(session).get(item_id)
        if instance is None or instance.user_id != user.id:
            raise NotFoundError(f"{label} not found")
        return instance

    return dependency


def existing_resource[RepoT: BaseRepository](
    repo_type: type[RepoT], label: str
) -> Callable[..., Coroutine[Any, Any, Any]]:
    """То же самое для справочников, у которых нет владельца."""

    async def dependency(item_id: ItemId, session: SessionDep) -> Any:
        instance = await repo_type(session).get(item_id)
        if instance is None:
            raise NotFoundError(f"{label} not found")
        return instance

    return dependency


TransactionDep = Annotated[
    Transaction, Depends(owned_resource(TransactionRepository, "Transaction"))
]
BudgetDep = Annotated[Budget, Depends(owned_resource(BudgetRepository, "Budget"))]
GoalDep = Annotated[Goal, Depends(owned_resource(GoalRepository, "Goal"))]

CategoryDep = Annotated[Category, Depends(existing_resource(CategoryRepository, "Category"))]
TagDep = Annotated[Tag, Depends(existing_resource(TagRepository, "Tag"))]
