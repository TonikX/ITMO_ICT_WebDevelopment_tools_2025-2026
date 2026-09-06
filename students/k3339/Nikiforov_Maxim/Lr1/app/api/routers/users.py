from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.api.dependencies import CurrentUser, DbSession
from app.core.security import hash_password, verify_password
from app.models.user import User
from app.schemas.common import Message
from app.schemas.user import PasswordChange, UserProfile, UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserProfile)
def get_me(current_user: CurrentUser, db: DbSession) -> User:
    statement = (
        select(User)
        .where(User.id == current_user.id)
        .options(selectinload(User.accounts), selectinload(User.budgets), selectinload(User.goals))
    )
    return db.scalar(statement)  # type: ignore[return-value]


@router.get("", response_model=list[UserRead])
def list_users(current_user: CurrentUser, db: DbSession) -> list[User]:
    return list(db.scalars(select(User).order_by(User.id)))


@router.post("/me/change-password", response_model=Message)
def change_password(payload: PasswordChange, current_user: CurrentUser, db: DbSession) -> Message:
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
    if verify_password(payload.new_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="New password must differ")
    current_user.hashed_password = hash_password(payload.new_password)
    db.commit()
    return Message(message="Password changed; existing tokens remain valid until expiration")
