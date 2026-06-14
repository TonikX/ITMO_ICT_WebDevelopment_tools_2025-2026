from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select

from app.db.connection import get_session
from app.models import Book, BookCreate, BookReadWithGenres, BookUpdate

router = APIRouter(prefix="/books", tags=["books"])


@router.get("")
def books_list(session: Session = Depends(get_session)) -> list[Book]:
    return session.exec(select(Book)).all()


@router.get("/{book_id}", response_model=BookReadWithGenres)
def books_get(book_id: int, session: Session = Depends(get_session)) -> Book:
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@router.post("")
def books_create(book: BookCreate, session: Session = Depends(get_session)) -> Book:
    db_book = Book.model_validate(book)
    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book


@router.patch("/{book_id}")
def books_update(book_id: int, book: BookUpdate, session: Session = Depends(get_session)) -> Book:
    db_book = session.get(Book, book_id)
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")

    for key, value in book.model_dump(exclude_unset=True).items():
        setattr(db_book, key, value)

    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book


@router.delete("/{book_id}")
def books_delete(book_id: int, session: Session = Depends(get_session)) -> dict[str, bool]:
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    session.delete(book)
    session.commit()
    return {"ok": True}
