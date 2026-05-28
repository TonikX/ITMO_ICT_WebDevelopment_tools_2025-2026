from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "travel_partner",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["app.tasks"],
)

celery_app.conf.update(task_track_started=True)
