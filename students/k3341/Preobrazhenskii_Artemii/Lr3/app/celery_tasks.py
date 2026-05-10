import asyncio

import aiohttp
from celery.utils.log import get_task_logger
from parser.parser import load_html_async

from app.celery_app import celery_app
from app.db.database import SessionLocal
from app.models.models import Task

logger = get_task_logger(__name__)


@celery_app.task(name="parse_url")
def parse_url(*, url: str, user_id: int) -> int:
    async def _run() -> int:
        async with aiohttp.ClientSession() as session:
            title = await load_html_async(session, url)

        if not isinstance(title, str):
            raise ValueError("Invalid parser result")

        async with SessionLocal() as db:
            task = Task(
                user_id=user_id,
                title=title,
                description=None,
                deadline=None,
                priority=None,
            )
            db.add(task)
            await db.commit()
            await db.refresh(task)
            logger.info("created task_id=%s for user_id=%s", task.id, user_id)
            return task.id

    return asyncio.run(_run())
