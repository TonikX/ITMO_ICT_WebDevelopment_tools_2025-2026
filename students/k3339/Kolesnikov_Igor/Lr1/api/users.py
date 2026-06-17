from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from auth.dependencies import get_current_active_user
from auth.security import hash_password, verify_password
from database.connection import get_session
from models import User
from schemas import PasswordChange, UserPublic

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserPublic)
def read_current_user(
    current_user: User = Depends(get_current_active_user),
) -> User:
    return current_user


@router.get("", response_model=list[UserPublic])
def list_users(
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_active_user),
) -> list[User]:
    return session.exec(select(User)).all()


@router.post("/change-password")
def change_password(
    data: PasswordChange,
    session: Session = Depends(get_session),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    if not verify_password(data.old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect old password")
    current_user.hashed_password = hash_password(data.new_password)
    session.add(current_user)
    session.commit()
    return {"detail": "Password updated successfully"}
