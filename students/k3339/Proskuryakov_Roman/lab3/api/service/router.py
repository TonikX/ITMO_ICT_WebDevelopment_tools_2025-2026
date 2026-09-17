from celery.result import AsyncResult
from fastapi import APIRouter, status

from app.api.deps import CurrentUserDep, PageDep

from . import clients
from .deps import ParsedPagesDep
from .schemas import BatchParseRequest, ParsedPageRead, ParseRequest, TaskAccepted, TaskStatus
from .tasks.celery_app import celery_app
from .tasks.parsing import parse_urls

router = APIRouter(prefix="/parser", tags=["Parser"])


@router.post("/run", response_model=ParsedPageRead, status_code=status.HTTP_201_CREATED)
async def run_parser(
    data: ParseRequest, pages: ParsedPagesDep, _: CurrentUserDep
) -> ParsedPageRead:
    result = await clients.parse(str(data.url))
    return await pages.save_result(result)


@router.post("/tasks", response_model=TaskAccepted, status_code=status.HTTP_202_ACCEPTED)
async def enqueue_parsing(data: BatchParseRequest, _: CurrentUserDep) -> TaskAccepted:
    task = parse_urls.delay([str(url) for url in data.urls])
    return TaskAccepted(task_id=task.id, status_url=f"/parser/tasks/{task.id}")


@router.get("/tasks/{task_id}", response_model=TaskStatus)
async def task_status(task_id: str, _: CurrentUserDep) -> TaskStatus:
    """Состояние задачи: PENDING → STARTED → SUCCESS или FAILURE."""
    result = AsyncResult(task_id, app=celery_app)

    if result.successful():
        return TaskStatus(task_id=task_id, state=result.state, result=result.result)
    if result.failed():
        return TaskStatus(task_id=task_id, state=result.state, error=str(result.info))
    return TaskStatus(task_id=task_id, state=result.state)


@router.get("/pages", response_model=list[ParsedPageRead])
async def list_parsed_pages(
    pages: ParsedPagesDep, page: PageDep, _: CurrentUserDep
) -> list[ParsedPageRead]:
    return await pages.recent(offset=page.offset, limit=page.limit)
