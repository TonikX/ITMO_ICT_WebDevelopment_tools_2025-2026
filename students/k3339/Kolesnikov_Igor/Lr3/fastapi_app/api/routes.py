"""Роуты основного FastAPI: синхронный и асинхронный парсинг, статус задач."""
from celery.result import AsyncResult
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from sqlmodel import select

from fastapi_app.database.connection import ParsedPage, get_session
from fastapi_app.services.parser_client import call_parser
from worker.celery_app import celery
from worker.tasks import parse_url_task

router = APIRouter()


class ParseRequest(BaseModel):
    url: str


@router.post("/parse-url")
def parse_url(request: ParseRequest) -> dict:
    """Синхронно: проксирует запрос в parser_service по HTTP и возвращает результат."""
    try:
        return call_parser(request.url)
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=502, detail=f"Parser service error: {exc}")


@router.post("/parse-url-async")
def parse_url_async(request: ParseRequest) -> dict:
    """Асинхронно: ставит задачу в очередь Celery и возвращает task_id."""
    task = parse_url_task.delay(request.url)
    return {"task_id": task.id, "status": "queued"}


@router.get("/tasks/{task_id}")
def get_task(task_id: str) -> dict:
    """Возвращает статус и (если готов) результат задачи Celery."""
    result = AsyncResult(task_id, app=celery)
    response = {"task_id": task_id, "status": result.status}
    if result.ready():
        if result.successful():
            response["result"] = result.result
        else:
            response["error"] = str(result.result)
    return response


@router.get("/pages")
def list_pages() -> list[ParsedPage]:
    """Список сохранённых результатов парсинга из PostgreSQL."""
    with get_session() as session:
        return session.exec(select(ParsedPage).order_by(ParsedPage.id)).all()
