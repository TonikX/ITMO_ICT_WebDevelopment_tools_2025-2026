from fastapi import APIRouter, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError

from app.api.dependencies import DbSession
from app.core.security import create_access_token, hash_password, verify_password
from app.models.category import Category
from app.models.user import User
from app.schemas.user import LoginRequest, Token, UserCreate, UserRead

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(payload: UserCreate, db: DbSession) -> User:
    email = payload.email.lower()
    exists = db.scalar(select(User).where(or_(User.email == email, User.username == payload.username)))
    if exists:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email or username already registered")
    user = User(email=email, username=payload.username, hashed_password=hash_password(payload.password))
    db.add(user)
    db.flush()
    db.add_all(
        [
            Category(user_id=user.id, name="Зарплата"),
            Category(user_id=user.id, name="Продукты"),
            Category(user_id=user.id, name="Транспорт"),
            Category(user_id=user.id, name="Переводы"),
        ]
    )
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email or username already registered") from None
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(payload: LoginRequest, db: DbSession) -> Token:
    user = db.scalar(select(User).where(User.email == payload.email.lower()))
    if user is None or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")
    return Token(access_token=create_access_token(user.id))
