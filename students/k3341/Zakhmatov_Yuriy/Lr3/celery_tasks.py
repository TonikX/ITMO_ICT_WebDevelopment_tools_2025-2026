import time
import logging
from celery_config import celery_app
from sqlmodel import Session, select
from datetime import datetime

from connection import engine, get_session
from models import ParsedPage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def parse_and_save(url: str) -> dict:
    """Функция парсинга с PostgreSQL"""
    try:
        import requests
        from bs4 import BeautifulSoup

        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        title = soup.title.string if soup.title else "No title"
        if title:
            title = title.strip()

        with Session(engine) as session:
            existing = session.exec(
                select(ParsedPage).where(ParsedPage.url == url)
            ).first()

            if existing:
                existing.title = title
                existing.parsed_at = datetime.now()
            else:
                page = ParsedPage(url=url, title=title)
                session.add(page)

            session.commit()

        return {
            "status": "success",
            "url": url,
            "title": title,
            "message": f"Successfully parsed: {title[:50]}..."
        }

    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "url": url,
            "error": str(e),
            "message": f"Failed to parse URL: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "url": url,
            "error": str(e),
            "message": f"Unexpected error: {str(e)}"
        }


@celery_app.task(bind=True, name="parse_url_task")
def parse_url_task(self, url: str):
    """Celery task for parsing a URL asynchronously"""
    task_id = self.request.id
    logger.info(f"Task {task_id}: Starting to parse URL: {url}")

    result = parse_and_save(url)
    result["task_id"] = task_id
    result["task_status"] = "completed"
    result["completed_at"] = time.time()

    if result["status"] == "success":
        logger.info(f"Task {task_id}: Successfully parsed URL: {url}")
    else:
        logger.error(f"Task {task_id}: Failed to parse URL: {url}, error: {result.get('error', 'Unknown error')}")

    return result


@celery_app.task(bind=True, name="health_check_task")
def health_check_task(self):
    """Health check task for Celery worker"""
    # Проверяем подключение к БД
    try:
        with Session(engine) as session:
            session.exec(select(ParsedPage).limit(1)).first()
        db_status = "ok"
    except Exception as e:
        db_status = f"error: {str(e)}"

    return {
        "status": "healthy",
        "worker": "celery_worker",
        "database": db_status,
        "timestamp": time.time(),
        "task_id": self.request.id
    }


@celery_app.task(bind=True, name="batch_parse_task")
def batch_parse_task(self, urls: list):
    """Celery task for parsing multiple URLs in batch"""
    task_id = self.request.id
    results = []

    logger.info(f"Task {task_id}: Starting batch parse of {len(urls)} URLs")

    for i, url in enumerate(urls):
        self.update_state(
            state="PROGRESS",
            meta={
                "current": i + 1,
                "total": len(urls),
                "status": f"Parsing URL {i + 1} of {len(urls)}"
            }
        )

        result = parse_and_save(url)
        result["url"] = url
        results.append(result)

    logger.info(f"Task {task_id}: Completed batch parse of {len(urls)} URLs")

    return {
        "task_id": task_id,
        "total_urls": len(urls),
        "successful": sum(1 for r in results if r["status"] == "success"),
        "failed": sum(1 for r in results if r["status"] == "error"),
        "results": results,
        "completed_at": time.time()
    }