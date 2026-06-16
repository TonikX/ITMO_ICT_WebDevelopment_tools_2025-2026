from typing import Annotated

from celery.result import AsyncResult
from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.db.session import get_session
from app.models.parsed_page import ParsedPage
from app.schemas.parser import ParsedPageRead, ParseRequest, ParseTaskResponse
from app.services.parser_client import parse_url_through_service
from app.tasks import celery_app, parse_url_task

router = APIRouter(prefix="/parser", tags=["parser"])


@router.post("/direct", response_model=ParsedPageRead)
def parse_direct(payload: ParseRequest) -> dict[str, object]:
    try:
        return parse_url_through_service(str(payload.url))
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc


@router.post("/queue", response_model=ParseTaskResponse, status_code=status.HTTP_202_ACCEPTED)
def parse_with_queue(payload: ParseRequest) -> ParseTaskResponse:
    task = parse_url_task.delay(str(payload.url))
    return ParseTaskResponse(task_id=task.id, status="queued")


@router.get("/queue/{task_id}")
def get_task_result(task_id: str) -> dict[str, object]:
    result = AsyncResult(task_id, app=celery_app)
    response: dict[str, object] = {"task_id": task_id, "status": result.status}
    if result.ready():
        response["result"] = result.result
    return response


@router.get("/pages", response_model=list[ParsedPageRead])
def list_pages(session: Annotated[Session, Depends(get_session)]) -> list[ParsedPage]:
    return list(session.exec(select(ParsedPage).order_by(ParsedPage.parsed_at.desc())).all())
