import httpx
from celery.result import AsyncResult
from fastapi import APIRouter, HTTPException

from app.celery_app import celery_app
from app.core.config import PARSER_URL
from app.tasks import parse_url_task

router = APIRouter(prefix="/parse", tags=["Parse"])


@router.post("/sync")
async def parse_sync(url: str):
    """Задание 2: синхронный вызов парсера в отдельном контейнере по HTTP."""
    parser_endpoint = f"{PARSER_URL.rstrip('/')}/parse"
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(parser_endpoint, params={"url": url})
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Parser service error: {exc}") from exc


@router.post("/async")
def parse_async(url: str):
    """Задание 3: постановка задачи парсинга в очередь Celery (Redis)."""
    task = parse_url_task.delay(url)
    return {
        "message": "Parsing task queued",
        "task_id": task.id,
        "status": "PENDING",
        "url": url,
    }


@router.get("/async/{task_id}")
def parse_async_status(task_id: str):
    """Проверка статуса и результата фоновой задачи."""
    result = AsyncResult(task_id, app=celery_app)
    payload = {
        "task_id": task_id,
        "status": result.status,
        "ready": result.ready(),
    }
    if result.failed():
        payload["error"] = str(result.result)
    elif result.successful():
        payload["result"] = result.result
    return payload
