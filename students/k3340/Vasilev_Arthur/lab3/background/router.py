from fastapi import APIRouter, status

from app.core.deps import CurrentUserDep
from background.schemas import ParseAccepted, ParseRequest
from background.tasks import parse_url

router = APIRouter(prefix="/parser", tags=["background parser"])


@router.post(
    "/",
    response_model=ParseAccepted,
    status_code=status.HTTP_202_ACCEPTED,
)
def start_parsing(payload: ParseRequest, current_user: CurrentUserDep) -> ParseAccepted:
    celery_task = parse_url.delay(str(payload.url), current_user.id)
    return ParseAccepted(task_id=celery_task.id, status="queued")
