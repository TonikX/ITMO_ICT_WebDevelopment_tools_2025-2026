from typing import Annotated

from celery.result import AsyncResult
from fastapi import Depends, FastAPI

from time_manager_lab3.application.use_cases import ApiUseCases
from time_manager_lab3.infra.persistence.database import create_schema
from time_manager_lab3.infra.tasks import celery_app
from time_manager_lab3.presentation.dependencies import get_use_cases
from time_manager_lab3.presentation.schemas import (
    ParsedPageResponse,
    ParsedPageRowResponse,
    ParseRequest,
    QueuedTaskResponse,
    TaskStatusResponse,
)

app = FastAPI(title="Time Manager Lab 3 API", version="0.1.0")


@app.on_event("startup")
def on_startup() -> None:
    create_schema()


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/parse/direct", response_model=ParsedPageResponse, tags=["parser"])
def parse_direct(
    request: ParseRequest,
    use_cases: Annotated[ApiUseCases, Depends(get_use_cases)],
) -> ParsedPageResponse:
    page = use_cases.parse_direct(str(request.url))
    return ParsedPageResponse(**page.__dict__)


@app.post("/parse/queued", response_model=QueuedTaskResponse, tags=["parser"])
def parse_queued(
    request: ParseRequest,
    use_cases: Annotated[ApiUseCases, Depends(get_use_cases)],
) -> QueuedTaskResponse:
    task_id = use_cases.parse_queued(str(request.url))
    return QueuedTaskResponse(task_id=task_id, status="queued")


@app.get("/tasks/{task_id}", response_model=TaskStatusResponse, tags=["parser"])
def task_status(task_id: str) -> TaskStatusResponse:
    result = AsyncResult(task_id, app=celery_app)
    payload = result.result if result.ready() else None
    return TaskStatusResponse(task_id=task_id, status=result.status, result=payload)


@app.get("/pages", response_model=list[ParsedPageRowResponse], tags=["parser"])
def pages(use_cases: Annotated[ApiUseCases, Depends(get_use_cases)]) -> list[ParsedPageRowResponse]:
    return [ParsedPageRowResponse.model_validate(page) for page in use_cases.list_pages()]
