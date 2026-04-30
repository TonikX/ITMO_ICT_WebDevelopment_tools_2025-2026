import asyncio
from celery_app import celery_app
from parser import parse_and_save


@celery_app.task(name="tasks.parse_urls_task")
def parse_urls_task(urls: list[str]):
        asyncio.run(parse_and_save(urls))
        return {
            "status": "success",
            "processed_count": len(urls),
            "urls": urls
        }