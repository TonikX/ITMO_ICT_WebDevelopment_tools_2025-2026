"""Отдельный микросервис парсера (FastAPI)."""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from fastapi_app.database.connection import init_db
from parser_service.parser import parse_and_save

app = FastAPI(title="Parser Service — Lab 3")


class ParseRequest(BaseModel):
    url: str


class ParseResult(BaseModel):
    id: int
    url: str
    title: str
    created_at: str


@app.on_event("startup")
def on_startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/parse", response_model=ParseResult)
def parse(request: ParseRequest) -> dict:
    try:
        return parse_and_save(request.url)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Parse failed: {exc}")
