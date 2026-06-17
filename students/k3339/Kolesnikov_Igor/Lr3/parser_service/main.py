"""Отдельный микросервис парсера (FastAPI)."""
from fastapi import FastAPI, HTTPException
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from fastapi_app.database.connection import init_db
from parser_service.parser import parse_and_save

# docs_url=None — отдаём Swagger из локальной статики, без обращения к CDN.
app = FastAPI(title="Parser Service — Lab 3", docs_url=None, redoc_url=None)

app.mount("/static", StaticFiles(directory="static"), name="static")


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


@app.get("/docs", include_in_schema=False)
def custom_swagger_ui() -> object:
    return get_swagger_ui_html(
        openapi_url=app.openapi_url,
        title=f"{app.title} — Swagger UI",
        swagger_js_url="/static/swagger-ui-bundle.js",
        swagger_css_url="/static/swagger-ui.css",
        swagger_favicon_url="/static/favicon.png",
    )


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/parse", response_model=ParseResult)
def parse(request: ParseRequest) -> dict:
    try:
        return parse_and_save(request.url)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Parse failed: {exc}")
