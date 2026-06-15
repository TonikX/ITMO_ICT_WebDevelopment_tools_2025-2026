from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.auth_utils import get_current_user, get_password_hash, verify_password
from app.connection import get_session
from app.models import User, UserChangePassword, UserRead

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me", response_model=UserRead)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user

@router.get("/", response_model=list[UserRead])
def get_users(session: Session = Depends(get_session), current_user: User = Depends(get_current_user)):

    users = session.exec(select(User)).all()
    return users

@router.patch("/change_password", response_model=UserRead)
def change_password(
        password_data: UserChangePassword,
        session: Session = Depends(get_session),
        current_user: User = Depends(get_current_user)
):
    if not verify_password(password_data.old_password, current_user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Old password is incorrect")

    current_user.hashed_password = get_password_hash(password_data.new_password)

    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    return current_user



