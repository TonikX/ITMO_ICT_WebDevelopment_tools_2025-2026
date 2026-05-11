from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.database import get_db
from app.deps import get_current_user
from app.models.models import Task, TaskTag, User
from app.schemas import PasswordChange, UserPublic
from app.security import hash_password, verify_password

router = APIRouter()


def _user_public_load():
    return (
        selectinload(User.tasks).selectinload(Task.time_entries),
        selectinload(User.tasks).selectinload(Task.tag_links).selectinload(TaskTag.tag),
    )


@router.get("/me", response_model=UserPublic)
async def read_me(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> UserPublic:
    stmt = select(User).where(User.id == user.id).options(*_user_public_load())
    row = (await db.scalars(stmt)).one()
    return UserPublic.model_validate(row)


@router.get("", response_model=list[UserPublic])
async def list_users(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)) -> list[UserPublic]:
    stmt = select(User).order_by(User.id).options(*_user_public_load())
    rows = (await db.scalars(stmt)).all()
    return [UserPublic.model_validate(u) for u in rows]


@router.patch("/me/password", status_code=status.HTTP_204_NO_CONTENT)
async def change_password(
    body: PasswordChange,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> None:
    if not verify_password(body.old_password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Wrong password")
    user.password_hash = hash_password(body.new_password)
    await db.commit()
