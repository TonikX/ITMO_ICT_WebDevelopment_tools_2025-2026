from fastapi import FastAPI

from api.auth import router as auth_router
from api.categories import router as categories_router
from api.tags import router as tags_router
from api.transactions import router as transactions_router
from api.users import router as users_router
from database.connection import init_db

app = FastAPI(title="Personal Finance Service — Lab 1")

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(categories_router)
app.include_router(tags_router)
app.include_router(transactions_router)


@app.on_event("startup")
def on_startup() -> None:
    init_db()
