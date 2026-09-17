from datetime import timedelta

from celery import Celery

from ..config import settings

celery_app = Celery(
    "finance",
    broker=settings.broker_url,
    backend=settings.broker_url,
    # Без include воркер не увидит задачи: сам по себе модуль с ними не импортируется.
    include=["service.tasks.parsing"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    # Статус STARTED полезен клиенту: без него задача до самого конца висит в PENDING.
    task_track_started=True,
    # Подтверждаем задачу после выполнения, а не после получения: если воркер
    # упадёт посреди работы, задача вернётся в очередь, а не пропадёт.
    task_acks_late=True,
    worker_prefetch_multiplier=1,
    result_expires=3600,
    beat_schedule={
        # Интервал, а не crontab: крон ограничен минутами внутри часа, а
        # расписание здесь должно одинаково работать и для 5 минут, и для суток.
        "refresh-reference-pages": {
            "task": "parser.refresh_reference_pages",
            "schedule": timedelta(minutes=settings.refresh_interval_minutes),
        }
    },
)
