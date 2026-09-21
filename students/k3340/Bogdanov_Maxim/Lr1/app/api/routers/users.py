from fastapi import APIRouter, HTTPException, status
from sqlalchemy import select

from app.api.deps import CurrentUser, DbSession
from app.core.security import hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserPasswordChange, UserPublic, UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
def read_me(current_user: CurrentUser) -> User:
    return current_user


@router.get("", response_model=list[UserPublic])
def list_users(db: DbSession, current_user: CurrentUser) -> list[User]:
    return list(db.scalars(select(User).order_by(User.id)))


@router.patch("/me/password", status_code=status.HTTP_204_NO_CONTENT)
def change_password(payload: UserPasswordChange, db: DbSession, current_user: CurrentUser) -> None:
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")
    current_user.hashed_password = hash_password(payload.new_password)
    db.commit()
