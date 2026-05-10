from datetime import datetime
import asyncio

import requests
from celery.utils.log import get_task_logger

from app.celery_app import celery_app
from app.db.database import SessionLocal
from app.models.models import Task

logger = get_task_logger(__name__)


@celery_app.task(name="parse_url")
def parse_url(*, url: str, user_id: int) -> int:
    response = requests.post("http://parser:8001/parse", json={"url": url}, timeout=30)
    response.raise_for_status()
    data = response.json()

    title = data.get("title")
    description = data.get("description")
    deadline = data.get("deadline")
    priority = data.get("priority")

    if not isinstance(title, str) or not isinstance(priority, int):
        raise ValueError("Invalid parser response")

    parsed_deadline = None
    if isinstance(deadline, str) and deadline:
        parsed_deadline = datetime.fromisoformat(deadline.replace("Z", "+00:00"))

    async def _save() -> int:
        async with SessionLocal() as db:
            task = Task(
                user_id=user_id,
                title=title[:255] or "Parsed task",
                description=description if isinstance(description, str) else None,
                deadline=parsed_deadline,
                priority=max(1, min(5, priority)),
            )
            db.add(task)
            await db.commit()
            await db.refresh(task)
            logger.info("created task_id=%s for user_id=%s", task.id, user_id)
            return task.id

    return asyncio.run(_save())
