from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from auth.security import hash_password
from database.connection import get_session
from models import User
from schemas import UserCreate, UserPublic

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserPublic, status_code=201)
def register(data: UserCreate, session: Session = Depends(get_session)) -> User:
    username_exists = session.exec(
        select(User).where(User.username == data.username)
    ).first()
    if username_exists:
        raise HTTPException(status_code=400, detail="Username already registered")

    email_exists = session.exec(
        select(User).where(User.email == data.email)
    ).first()
    if email_exists:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        username=data.username,
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
