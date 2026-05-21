from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.db.connection import get_session
from app.dependencies import get_current_user
from app.models import Book, BookGenreLink, BookGenreLinkCreate, Genre, User

router = APIRouter(prefix="/book-genre-links", tags=["book-genre-links"])


@router.get("", response_model=list[BookGenreLink])
def book_genre_links_list(session: Session = Depends(get_session)) -> list[BookGenreLink]:
    return session.exec(select(BookGenreLink)).all()


@router.post("", response_model=BookGenreLink)
def book_genre_links_create(
    payload: BookGenreLinkCreate,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> BookGenreLink:
    if not session.get(Book, payload.book_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    if not session.get(Genre, payload.genre_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Genre not found")

    link = BookGenreLink.model_validate(payload)
    session.add(link)
    session.commit()
    session.refresh(link)
    return link


@router.delete("/{book_id}/{genre_id}")
def book_genre_links_delete(
    book_id: int,
    genre_id: int,
    session: Session = Depends(get_session),
    _: User = Depends(get_current_user),
) -> dict[str, bool]:
    link = session.get(BookGenreLink, (book_id, genre_id))
    if not link:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Link not found")

    session.delete(link)
    session.commit()
    return {"ok": True}
