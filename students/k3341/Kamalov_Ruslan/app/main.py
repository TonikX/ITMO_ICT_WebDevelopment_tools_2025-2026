from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api import auth, books, categories, exchanges, parser, tags
from app.db.session import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Bookcrossing API", version="1.0.0", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(categories.router)
app.include_router(tags.router)
app.include_router(books.router)
app.include_router(exchanges.router)
app.include_router(parser.router)


@app.get("/")
def root() -> dict[str, str]:
    return {"service": "bookcrossing-api"}
