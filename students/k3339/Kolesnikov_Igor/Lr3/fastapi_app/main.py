"""Главное FastAPI-приложение ЛР3."""
from fastapi import FastAPI

from fastapi_app.api.routes import router
from fastapi_app.database.connection import init_db

app = FastAPI(title="Main FastAPI App — Lab 3")

app.include_router(router)


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
