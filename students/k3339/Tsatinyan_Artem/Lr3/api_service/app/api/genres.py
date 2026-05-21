from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.db.connection import get_session
from app.dependencies import get_current_user
from app.models import Genre, GenreCreate, GenreUpdate, User

router = APIRouter(prefix="/genres", tags=["genres"])


@router.get("", response_model=list[Genre])
def genres_list(session: Session = Depends(get_session)) -> list[Genre]:
    return session.exec(select(Genre)).all()


@router.get("/{genre_id}", response_model=Genre)
def genres_get(genre_id: int, session: Session = Depends(get_session)) -> Genre:
    genre = session.get(Genre, genre_id)
    if not genre:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Genre not found")
    return genre


@router.post("", response_model=Genre)
def genres_create(
    genre: GenreCreate,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> Genre:
    db_genre = Genre.model_validate(genre)
    session.add(db_genre)
    session.commit()
    session.refresh(db_genre)
    return db_genre


@router.patch("/{genre_id}", response_model=Genre)
def genres_update(
    genre_id: int,
    payload: GenreUpdate,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> Genre:
    db_genre = session.get(Genre, genre_id)
    if not db_genre:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Genre not found")

    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(db_genre, key, value)

    session.add(db_genre)
    session.commit()
    session.refresh(db_genre)
    return db_genre


@router.delete("/{genre_id}")
def genres_delete(
    genre_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> dict[str, bool]:
    genre = session.get(Genre, genre_id)
    if not genre:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Genre not found")

    session.delete(genre)
    session.commit()
    return {"ok": True}
