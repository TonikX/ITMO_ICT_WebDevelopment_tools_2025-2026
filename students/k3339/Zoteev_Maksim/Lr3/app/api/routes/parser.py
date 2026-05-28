import httpx
from fastapi import APIRouter, HTTPException

from app.api.deps import SessionDep
from app.celery_app import celery_app
from app.core.config import settings
from app.models import Interest
from app.schemas.parser import (
    ParseRequest,
    ParseResponse,
    ParseTaskResponse,
    ParseTaskResult,
)
from app.tasks import parse_and_save_task

router = APIRouter(prefix="/parser", tags=["parser"])


@router.post("/sync", response_model=ParseResponse)
async def parse_sync(payload: ParseRequest, session: SessionDep) -> ParseResponse:
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                f"{settings.parser_service_url}/parse",
                json={"url": payload.url},
            )
            response.raise_for_status()
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Parser service error: {exc}") from exc

    data = response.json()
    interest = Interest(
        name=data["title"][:255],
        description=f"Parsed from {data['url']}",
    )
    session.add(interest)
    await session.commit()
    await session.refresh(interest)

    return ParseResponse(url=data["url"], title=data["title"], interest_id=interest.id)


@router.post("/async", response_model=ParseTaskResponse)
def parse_async(payload: ParseRequest) -> ParseTaskResponse:
    task = parse_and_save_task.delay(payload.url)
    return ParseTaskResponse(task_id=task.id, status="queued")


@router.get("/result/{task_id}", response_model=ParseTaskResult)
def parse_result(task_id: str) -> ParseTaskResult:
    result = celery_app.AsyncResult(task_id)

    if result.successful():
        return ParseTaskResult(task_id=task_id, status=result.status, result=result.result)
    if result.failed():
        return ParseTaskResult(task_id=task_id, status=result.status, error=str(result.result))
    return ParseTaskResult(task_id=task_id, status=result.status)
