from celery_worker.celery_app import app
from task2.parser import parse_url_sync

@app.task(name="parse_url_task")
def parse_url_task(url: str) -> dict:
    result = parse_url_sync(url=url, approach="celery_worker")
    return result