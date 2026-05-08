from celery import Celery

from time_manager_lab3.application.parser import parse_url
from time_manager_lab3.infra.config import settings
from time_manager_lab3.infra.persistence.database import SessionFactory, create_schema
from time_manager_lab3.infra.persistence.repository import ParsedPageRepository

celery_app = Celery("time_manager_lab3", broker=settings.redis_url, backend=settings.redis_url)


@celery_app.task(name="parse_url_task")  # type: ignore[untyped-decorator]
def parse_url_task(url: str) -> dict[str, str | None]:
    create_schema()
    page = parse_url(url, source="celery")
    with SessionFactory() as session:
        ParsedPageRepository(session).save(page)
    return {
        "url": page.url,
        "title": page.title,
        "source": page.source,
        "status": page.status,
        "error": page.error,
    }
