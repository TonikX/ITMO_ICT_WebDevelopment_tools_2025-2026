from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select

from app.db.connection import get_session
from app.dependencies import get_current_user
from app.models import Book, BookGenreLink, LibraryItem, User, UserLibraryProfileRead, UserRead, UserReadWithItems, UserUpdate

router = APIRouter(prefix="/users", tags=["users"])


@router.get("", response_model=list[UserRead])
def users_list(session: Session = Depends(get_session)) -> list[User]:
    return session.exec(select(User)).all()


@router.get("/me", response_model=UserRead)
def users_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.patch("/me", response_model=UserRead)
def users_update_me(
    payload: UserUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> User:
    if payload.email and payload.email != current_user.email:
        existing_email = session.exec(select(User).where(User.email == payload.email)).first()
        if existing_email:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email is already registered")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(current_user, key, value)

    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    return current_user


@router.delete("/me")
def users_deactivate_me(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> dict[str, bool]:
    current_user.is_active = False
    session.add(current_user)
    session.commit()
    return {"ok": True}


@router.get("/{user_id}", response_model=UserReadWithItems)
def users_get(user_id: int, session: Session = Depends(get_session)) -> User:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user


@router.get("/{user_id}/library", response_model=UserLibraryProfileRead)
def users_library(user_id: int, session: Session = Depends(get_session)) -> User:
    statement = (
        select(User)
        .where(User.id == user_id)
        .options(
            selectinload(User.library_items)
            .selectinload(LibraryItem.book)
            .selectinload(Book.genre_links)
            .selectinload(BookGenreLink.genre)
        )
    )
    user = session.exec(statement).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user
