from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import get_db
from app.deps import get_current_user
from app.models.models import User
from app.schemas import PasswordChange, UserPublic
from app.security import hash_password, verify_password

router = APIRouter()


@router.get("/me", response_model=UserPublic)
async def read_me(user: User = Depends(get_current_user)) -> UserPublic:
    return UserPublic.model_validate(user)


@router.get("", response_model=list[UserPublic])
async def list_users(db: AsyncSession = Depends(get_db), _: User = Depends(get_current_user)) -> list[UserPublic]:
    rows = (await db.scalars(select(User).order_by(User.id))).all()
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
