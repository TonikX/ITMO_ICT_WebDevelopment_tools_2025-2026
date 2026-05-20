from fastapi import FastAPI

from app.api.auth import router as auth_router
from app.api.book_genre_links import router as book_genre_links_router
from app.api.books import router as books_router
from app.api.exchange_requests import router as exchange_requests_router
from app.api.genres import router as genres_router
from app.api.library_items import router as library_items_router
from app.api.parser import router as parser_router
from app.api.users import router as users_router

app = FastAPI(title="BookCrossing Laboratory Work API with parser queue")

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(genres_router)
app.include_router(books_router)
app.include_router(book_genre_links_router)
app.include_router(library_items_router)
app.include_router(exchange_requests_router)
app.include_router(parser_router)


@app.get("/")
def hello() -> str:
    return "BookCrossing laboratory work"
