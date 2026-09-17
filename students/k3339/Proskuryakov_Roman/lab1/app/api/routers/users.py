from fastapi import APIRouter, status

from ...core.exceptions import ConflictError
from ...core.security import verify_password
from ...schemas.user import PasswordChange, UserRead, UserUpdate
from ..deps import CurrentUserDep, PageDep, UsersDep

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=UserRead)
async def read_me(user: CurrentUserDep) -> UserRead:
    return user


@router.get("", response_model=list[UserRead])
async def list_users(users: UsersDep, page: PageDep, _: CurrentUserDep) -> list[UserRead]:
    """Список пользователей — требование задания на 15 баллов.

    В боевом сервисе такую ручку либо закрывают ролью администратора,
    либо не делают вовсе: она раскрывает всю базу логинов и почт.
    """
    return await users.list(offset=page.offset, limit=page.limit)


@router.patch("/me", response_model=UserRead)
async def update_me(data: UserUpdate, user: CurrentUserDep, users: UsersDep) -> UserRead:
    return await users.update(user, **data.model_dump(exclude_unset=True))


@router.post("/me/password", response_model=UserRead)
async def change_password(data: PasswordChange, user: CurrentUserDep, users: UsersDep) -> UserRead:
    if not verify_password(data.old_password, user.hashed_password):
        raise ConflictError("Wrong current password")
    return await users.set_password(user, data.new_password)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_me(user: CurrentUserDep, users: UsersDep) -> None:
    await users.delete(user)
