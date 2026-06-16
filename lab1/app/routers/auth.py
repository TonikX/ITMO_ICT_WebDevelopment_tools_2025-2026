from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth.security import create_access_token, hash_password, verify_password
from app.config import PASSWORD_RESET_CODE
from app.database import get_session
from app.models import User
from app.schemas.auth import ChangePasswordRequest, LoginRequest, Token
from app.schemas.user import UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, session: Session = Depends(get_session)) -> User:
    existing = session.exec(select(User).where(User.email == data.email)).first()
    if existing:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Email already registered")

    user = User(
        email=data.email,
        hashed_password=hash_password(data.password),
        full_name=data.full_name,
        bio=data.bio,
        skills=data.skills,
        experience=data.experience,
        preferences=data.preferences,
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(data: LoginRequest, session: Session = Depends(get_session)) -> Token:
    user = session.exec(select(User).where(User.email == data.email)).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid email or password")
    return Token(access_token=create_access_token(user.id))


@router.post("/change-password", response_model=UserRead)
def change_password(
    data: ChangePasswordRequest, session: Session = Depends(get_session)
) -> User:
    if data.code != PASSWORD_RESET_CODE:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid reset code")

    user = session.exec(select(User).where(User.email == data.email)).first()
    if not user:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")

    user.hashed_password = hash_password(data.new_password)
    session.add(user)
    session.commit()
    session.refresh(user)
    return user
