from typing import List

from fastapi import Depends, FastAPI, HTTPException
from sqlmodel import Session, select

from connection import get_session, init_db
from models import (
    Book,
    BookCreate,
    BookGenreLink,
    BookGenreLinkCreate,
    BookReadWithGenres,
    BookUpdate,
    ExchangeRequest,
    ExchangeRequestCreate,
    ExchangeRequestReadWithRelations,
    ExchangeRequestUpdate,
    Genre,
    GenreCreate,
    GenreUpdate,
    LibraryItem,
    LibraryItemCreate,
    LibraryItemReadWithRelations,
    LibraryItemUpdate,
    User,
    UserCreate,
    UserUpdate,
)

app = FastAPI(title="BookCrossing Practice 2 API")


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/")
def hello() -> str:
    return "BookCrossing Practice 2 with SQLModel"


@app.get("/users")
def users_list(session: Session = Depends(get_session)) -> List[User]:
    return session.exec(select(User)).all()


@app.get("/users/{user_id}")
def users_get(user_id: int, session: Session = Depends(get_session)) -> User:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.post("/users")
def users_create(user: UserCreate, session: Session = Depends(get_session)) -> User:
    db_user = User.model_validate(user)
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@app.patch("/users/{user_id}")
def users_update(user_id: int, user: UserUpdate, session: Session = Depends(get_session)) -> User:
    db_user = session.get(User, user_id)
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    user_data = user.model_dump(exclude_unset=True)
    for key, value in user_data.items():
        setattr(db_user, key, value)

    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user


@app.delete("/users/{user_id}")
def users_delete(user_id: int, session: Session = Depends(get_session)) -> dict[str, bool]:
    user = session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    session.delete(user)
    session.commit()
    return {"ok": True}


@app.get("/genres")
def genres_list(session: Session = Depends(get_session)) -> List[Genre]:
    return session.exec(select(Genre)).all()


@app.get("/genres/{genre_id}")
def genres_get(genre_id: int, session: Session = Depends(get_session)) -> Genre:
    genre = session.get(Genre, genre_id)
    if not genre:
        raise HTTPException(status_code=404, detail="Genre not found")
    return genre


@app.post("/genres")
def genres_create(genre: GenreCreate, session: Session = Depends(get_session)) -> Genre:
    db_genre = Genre.model_validate(genre)
    session.add(db_genre)
    session.commit()
    session.refresh(db_genre)
    return db_genre


@app.patch("/genres/{genre_id}")
def genres_update(genre_id: int, genre: GenreUpdate, session: Session = Depends(get_session)) -> Genre:
    db_genre = session.get(Genre, genre_id)
    if not db_genre:
        raise HTTPException(status_code=404, detail="Genre not found")

    genre_data = genre.model_dump(exclude_unset=True)
    for key, value in genre_data.items():
        setattr(db_genre, key, value)

    session.add(db_genre)
    session.commit()
    session.refresh(db_genre)
    return db_genre


@app.delete("/genres/{genre_id}")
def genres_delete(genre_id: int, session: Session = Depends(get_session)) -> dict[str, bool]:
    genre = session.get(Genre, genre_id)
    if not genre:
        raise HTTPException(status_code=404, detail="Genre not found")

    session.delete(genre)
    session.commit()
    return {"ok": True}


@app.get("/books")
def books_list(session: Session = Depends(get_session)) -> List[Book]:
    return session.exec(select(Book)).all()


@app.get("/books/{book_id}", response_model=BookReadWithGenres)
def books_get(book_id: int, session: Session = Depends(get_session)) -> Book:
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.post("/books")
def books_create(book: BookCreate, session: Session = Depends(get_session)) -> Book:
    db_book = Book.model_validate(book)
    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book


@app.patch("/books/{book_id}")
def books_update(book_id: int, book: BookUpdate, session: Session = Depends(get_session)) -> Book:
    db_book = session.get(Book, book_id)
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")

    book_data = book.model_dump(exclude_unset=True)
    for key, value in book_data.items():
        setattr(db_book, key, value)

    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book


@app.delete("/books/{book_id}")
def books_delete(book_id: int, session: Session = Depends(get_session)) -> dict[str, bool]:
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    session.delete(book)
    session.commit()
    return {"ok": True}


@app.get("/book-genre-links")
def book_genre_links_list(session: Session = Depends(get_session)) -> List[BookGenreLink]:
    return session.exec(select(BookGenreLink)).all()


@app.post("/book-genre-links")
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


@app.delete("/book-genre-links/{book_id}/{genre_id}")
def book_genre_links_delete(
    book_id: int, genre_id: int, session: Session = Depends(get_session)
) -> dict[str, bool]:
    link = session.get(BookGenreLink, (book_id, genre_id))
    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    session.delete(link)
    session.commit()
    return {"ok": True}


@app.get("/library-items")
def library_items_list(session: Session = Depends(get_session)) -> List[LibraryItem]:
    return session.exec(select(LibraryItem)).all()


@app.get("/library-items/{item_id}", response_model=LibraryItemReadWithRelations)
def library_items_get(item_id: int, session: Session = Depends(get_session)) -> LibraryItem:
    item = session.get(LibraryItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Library item not found")
    return item


@app.post("/library-items")
def library_items_create(
    item: LibraryItemCreate, session: Session = Depends(get_session)
) -> LibraryItem:
    if not session.get(User, item.owner_id):
        raise HTTPException(status_code=404, detail="Owner not found")
    if not session.get(Book, item.book_id):
        raise HTTPException(status_code=404, detail="Book not found")

    db_item = LibraryItem.model_validate(item)
    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@app.patch("/library-items/{item_id}")
def library_items_update(
    item_id: int, item: LibraryItemUpdate, session: Session = Depends(get_session)
) -> LibraryItem:
    db_item = session.get(LibraryItem, item_id)
    if not db_item:
        raise HTTPException(status_code=404, detail="Library item not found")

    item_data = item.model_dump(exclude_unset=True)

    if "owner_id" in item_data and not session.get(User, item_data["owner_id"]):
        raise HTTPException(status_code=404, detail="Owner not found")
    if "book_id" in item_data and not session.get(Book, item_data["book_id"]):
        raise HTTPException(status_code=404, detail="Book not found")

    for key, value in item_data.items():
        setattr(db_item, key, value)

    session.add(db_item)
    session.commit()
    session.refresh(db_item)
    return db_item


@app.delete("/library-items/{item_id}")
def library_items_delete(item_id: int, session: Session = Depends(get_session)) -> dict[str, bool]:
    item = session.get(LibraryItem, item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Library item not found")

    session.delete(item)
    session.commit()
    return {"ok": True}


@app.get("/exchange-requests")
def exchange_requests_list(session: Session = Depends(get_session)) -> List[ExchangeRequest]:
    return session.exec(select(ExchangeRequest)).all()


@app.get(
    "/exchange-requests/{request_id}",
    response_model=ExchangeRequestReadWithRelations,
)
def exchange_requests_get(
    request_id: int, session: Session = Depends(get_session)
) -> ExchangeRequest:
    exchange_request = session.get(ExchangeRequest, request_id)
    if not exchange_request:
        raise HTTPException(status_code=404, detail="Exchange request not found")
    return exchange_request


@app.post("/exchange-requests")
def exchange_requests_create(
    exchange_request: ExchangeRequestCreate, session: Session = Depends(get_session)
) -> ExchangeRequest:
    if not session.get(User, exchange_request.requester_id):
        raise HTTPException(status_code=404, detail="Requester not found")
    if not session.get(LibraryItem, exchange_request.requested_item_id):
        raise HTTPException(status_code=404, detail="Requested item not found")
    if exchange_request.offered_item_id and not session.get(
        LibraryItem, exchange_request.offered_item_id
    ):
        raise HTTPException(status_code=404, detail="Offered item not found")

    db_request = ExchangeRequest.model_validate(exchange_request)
    session.add(db_request)
    session.commit()
    session.refresh(db_request)
    return db_request


@app.patch("/exchange-requests/{request_id}")
def exchange_requests_update(
    request_id: int,
    exchange_request: ExchangeRequestUpdate,
    session: Session = Depends(get_session),
) -> ExchangeRequest:
    db_request = session.get(ExchangeRequest, request_id)
    if not db_request:
        raise HTTPException(status_code=404, detail="Exchange request not found")

    request_data = exchange_request.model_dump(exclude_unset=True)

    if "requester_id" in request_data and not session.get(User, request_data["requester_id"]):
        raise HTTPException(status_code=404, detail="Requester not found")
    if "requested_item_id" in request_data and not session.get(
        LibraryItem, request_data["requested_item_id"]
    ):
        raise HTTPException(status_code=404, detail="Requested item not found")
    if (
        "offered_item_id" in request_data
        and request_data["offered_item_id"] is not None
        and not session.get(LibraryItem, request_data["offered_item_id"])
    ):
        raise HTTPException(status_code=404, detail="Offered item not found")

    for key, value in request_data.items():
        setattr(db_request, key, value)

    session.add(db_request)
    session.commit()
    session.refresh(db_request)
    return db_request


@app.delete("/exchange-requests/{request_id}")
def exchange_requests_delete(
    request_id: int, session: Session = Depends(get_session)
) -> dict[str, bool]:
    exchange_request = session.get(ExchangeRequest, request_id)
    if not exchange_request:
        raise HTTPException(status_code=404, detail="Exchange request not found")

    session.delete(exchange_request)
    session.commit()
    return {"ok": True}
