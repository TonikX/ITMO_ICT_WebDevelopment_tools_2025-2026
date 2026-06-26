"""Главное FastAPI-приложение ЛР3."""
from fastapi import FastAPI
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.staticfiles import StaticFiles

from fastapi_app.api.routes import router
from fastapi_app.database.connection import init_db

# docs_url=None — отключаем встроенный Swagger с CDN, отдаём его из локальной статики.
app = FastAPI(title="Main FastAPI App — Lab 3", docs_url=None, redoc_url=None)

app.mount("/static", StaticFiles(directory="static"), name="static")
app.include_router(router)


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
