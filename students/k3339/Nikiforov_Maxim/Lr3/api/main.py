from typing import Any
import os

from celery.result import AsyncResult
from fastapi import FastAPI, HTTPException, status
import httpx
from pydantic import BaseModel, HttpUrl

from worker.celery_app import celery_app
from worker.tasks import parse_url_task

PARSER_SERVICE_URL = os.getenv("PARSER_SERVICE_URL", "http://parser:8001")
app = FastAPI(title="Finance parser gateway", version="1.0.0")


class ParseRequest(BaseModel):
    url: HttpUrl


class TaskCreated(BaseModel):
    task_id: str
    status: str


class TaskState(BaseModel):
    task_id: str
    status: str
    result: Any | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/parser/direct")
async def parse_direct(payload: ParseRequest) -> dict[str, Any]:
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(f"{PARSER_SERVICE_URL}/parse", json={"url": str(payload.url)})
            response.raise_for_status()
            return response.json()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Parser service failed: {exc}") from exc


@app.post("/api/v1/parser/tasks", response_model=TaskCreated, status_code=status.HTTP_202_ACCEPTED)
def enqueue_parse(payload: ParseRequest) -> TaskCreated:
    task = parse_url_task.delay(str(payload.url))
    return TaskCreated(task_id=task.id, status="PENDING")


@app.get("/api/v1/parser/tasks/{task_id}", response_model=TaskState)
def get_task(task_id: str) -> TaskState:
    task = AsyncResult(task_id, app=celery_app)
    result: Any | None = None
    if task.successful():
        result = task.result
    elif task.failed():
        result = {"error": str(task.result)}
    return TaskState(task_id=task_id, status=task.status, result=result)
