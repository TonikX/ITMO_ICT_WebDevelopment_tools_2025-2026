from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db.connection import get_session
from app.models import User, UserCreate, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("")
def users_list(session: Session = Depends(get_session)) -> list[User]:
    return session.exec(select(User)).all()


@router.get("/{user_id}")
def users_get(user_id: int, session: Session = Depends(get_session)) -> User:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.post("")
def users_create(user: UserCreate, session: Session = Depends(get_session)) -> User:
    db_user = User.model_validate(user)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@router.patch("/{user_id}")
def users_update(user_id: int, user: UserUpdate, session: Session = Depends(get_session)) -> User:
    db_user = session.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    for key, value in user.model_dump(exclude_unset=True).items():
        setattr(db_user, key, value)

    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@router.delete("/{user_id}")
def users_delete(user_id: int, session: Session = Depends(get_session)) -> dict[str, bool]:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(user)
    session.commit()
    return {"ok": True}
