from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel, HttpUrl

from app.services.parser import enqueue_parse_task, fetch_parsed_page, get_task_status

router = APIRouter(prefix="/parse", tags=["Parser"])


class ParseUrlRequest(BaseModel):
    url: HttpUrl


class ParseUrlResponse(BaseModel):
    message: str
    url: str
    title: str
    page_id: int


class ParseQueuedResponse(BaseModel):
    task_id: str
    state: str


class ParseTaskStatusResponse(BaseModel):
    task_id: str
    state: str
    result: Optional[ParseUrlResponse] = None
    error: Optional[str] = None


@router.post("/", response_model=ParseUrlResponse)
async def parse_url(payload: ParseUrlRequest) -> ParseUrlResponse:
    data = await fetch_parsed_page(str(payload.url))
    return ParseUrlResponse.model_validate(data)


@router.post("/async", response_model=ParseQueuedResponse)
async def parse_url_queued(payload: ParseUrlRequest) -> ParseQueuedResponse:
    task = enqueue_parse_task(str(payload.url))
    return ParseQueuedResponse(task_id=task.id, state="pending")


@router.get("/tasks/{task_id}", response_model=ParseTaskStatusResponse)
async def parse_task_status(task_id: str) -> ParseTaskStatusResponse:
    data = await get_task_status(task_id)
    result = data.get("result")
    return ParseTaskStatusResponse(
        task_id=data["task_id"],
        state=data["state"],
        result=ParseUrlResponse.model_validate(result) if result is not None else None,
        error=data.get("error"),
    )
