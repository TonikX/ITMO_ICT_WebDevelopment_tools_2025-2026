from typing import List

from fastapi import FastAPI, HTTPException

from models import Book, BookCreateResponse, Owner, OwnerCreateResponse

app = FastAPI(title="BookCrossing API")


temp_owners = [
    {
        "id": 1,
        "name": "Анна Смирнова",
        "city": "Санкт-Петербург",
        "email": "anna@example.com",
    },
    {
        "id": 2,
        "name": "Илья Петров",
        "city": "Москва",
        "email": "ilya@example.com",
    },
]


temp_books = [
    {
        "id": 1,
        "title": "Мастер и Маргарита",
        "author": "Михаил Булгаков",
        "condition": "good",
        "owner": temp_owners[0],
        "genres": [
            {
                "id": 1,
                "name": "Роман",
                "description": "Художественная проза большого объема",
            },
            {
                "id": 2,
                "name": "Мистика",
                "description": "Произведения с загадочной или сверхъестественной линией",
            },
        ],
    },
    {
        "id": 2,
        "title": "Пикник на обочине",
        "author": "Аркадий и Борис Стругацкие",
        "condition": "excellent",
        "owner": temp_owners[1],
        "genres": [
            {
                "id": 3,
                "name": "Научная фантастика",
                "description": "Произведения о технологиях, будущем и исследованиях",
            }
        ],
    },
]


@app.get("/")
def hello() -> str:
    return "Hello, BookCrossing!"


@app.get("/books")
def books_list() -> List[Book]:
    return temp_books


@app.get("/books/{book_id}")
def books_get(book_id: int) -> Book:
    for book in temp_books:
        if book["id"] == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")


@app.post("/books")
def books_create(book: Book) -> BookCreateResponse:
    book_to_append = book.model_dump()
    temp_books.append(book_to_append)
    return {"status": 200, "data": book}


@app.put("/books/{book_id}")
def books_update(book_id: int, book: Book) -> List[Book]:
    for index, current_book in enumerate(temp_books):
        if current_book["id"] == book_id:
            temp_books[index] = book.model_dump()
            return temp_books
    raise HTTPException(status_code=404, detail="Book not found")


@app.delete("/books/{book_id}")
def books_delete(book_id: int) -> dict[str, str | int]:
    for index, book in enumerate(temp_books):
        if book["id"] == book_id:
            temp_books.pop(index)
            return {"status": 200, "message": "deleted"}
    raise HTTPException(status_code=404, detail="Book not found")


@app.get("/owners")
def owners_list() -> List[Owner]:
    return temp_owners


@app.get("/owners/{owner_id}")
def owners_get(owner_id: int) -> Owner:
    for owner in temp_owners:
        if owner["id"] == owner_id:
            return owner
    raise HTTPException(status_code=404, detail="Owner not found")


@app.post("/owners")
def owners_create(owner: Owner) -> OwnerCreateResponse:
    owner_to_append = owner.model_dump()
    temp_owners.append(owner_to_append)
    return {"status": 200, "data": owner}


@app.put("/owners/{owner_id}")
def owners_update(owner_id: int, owner: Owner) -> List[Owner]:
    for index, current_owner in enumerate(temp_owners):
        if current_owner["id"] == owner_id:
            temp_owners[index] = owner.model_dump()
            return temp_owners
    raise HTTPException(status_code=404, detail="Owner not found")


@app.delete("/owners/{owner_id}")
def owners_delete(owner_id: int) -> dict[str, str | int]:
    for index, owner in enumerate(temp_owners):
        if owner["id"] == owner_id:
            temp_owners.pop(index)
            return {"status": 200, "message": "deleted"}
    raise HTTPException(status_code=404, detail="Owner not found")
