from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.core.security import create_access_token, hash_password, verify_password
from app.db.connection import get_session
from app.dependencies import get_current_user
from app.models import AuthResponse, ChangePassword, User, UserLogin, UserRead, UserRegister

router = APIRouter(prefix="/auth", tags=["auth"])


def _build_auth_response(user: User) -> AuthResponse:
    return AuthResponse(
        access_token=create_access_token(user.email),
        user=UserRead.model_validate(user),
    )


@router.post("/register", response_model=AuthResponse)
def register(user_data: UserRegister, session: Session = Depends(get_session)) -> AuthResponse:
    existing_user = session.exec(select(User).where(User.email == user_data.email)).first()
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email is already registered")

    user = User(
        full_name=user_data.full_name,
        city=user_data.city,
        email=user_data.email,
        bio=user_data.bio,
        password_hash=hash_password(user_data.password),
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return _build_auth_response(user)


@router.post("/login", response_model=AuthResponse)
def login(credentials: UserLogin, session: Session = Depends(get_session)) -> AuthResponse:
    user = session.exec(select(User).where(User.email == credentials.email)).first()
    if not user or not verify_password(credentials.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid email or password")
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="User is inactive")

    return _build_auth_response(user)


@router.get("/me", response_model=UserRead)
def auth_me(current_user: User = Depends(get_current_user)) -> UserRead:
    return UserRead.model_validate(current_user)


@router.patch("/change-password")
def change_password(
    payload: ChangePassword,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> dict[str, bool]:
    if not verify_password(payload.current_password, current_user.password_hash):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Current password is incorrect")

    current_user.password_hash = hash_password(payload.new_password)
    session.add(current_user)
    session.commit()
    return {"ok": True}
