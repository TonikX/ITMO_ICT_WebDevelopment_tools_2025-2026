from fastapi import APIRouter, Depends
from sqlmodel import Session, select

from auth.dependencies import get_current_active_user
from database.connection import get_session
from models import User
from schemas import UserPublic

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
