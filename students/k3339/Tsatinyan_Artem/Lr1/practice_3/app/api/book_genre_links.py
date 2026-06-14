from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db.connection import get_session
from app.models import Book, BookGenreLink, BookGenreLinkCreate, Genre

router = APIRouter(prefix="/book-genre-links", tags=["book-genre-links"])


@router.get("")
def book_genre_links_list(session: Session = Depends(get_session)) -> list[BookGenreLink]:
    return session.exec(select(BookGenreLink)).all()


@router.post("")
def book_genre_links_create(
    link: BookGenreLinkCreate, session: Session = Depends(get_session)
) -> BookGenreLink:
    if not session.get(Book, link.book_id):
        raise HTTPException(status_code=404, detail="Book not found")
    if not session.get(Genre, link.genre_id):
        raise HTTPException(status_code=404, detail="Genre not found")

    db_link = BookGenreLink.model_validate(link)
    session.add(db_link)
    session.commit()
    session.refresh(db_link)
    return db_link


@router.delete("/{book_id}/{genre_id}")
def book_genre_links_delete(
    book_id: int, genre_id: int, session: Session = Depends(get_session)
) -> dict[str, bool]:
    link = session.get(BookGenreLink, (book_id, genre_id))
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    session.delete(link)
    session.commit()
    return {"ok": True}
