# Celery

## Redis

Redis используется Celery одновременно как **broker** (очередь задач) и
**result backend** (хранение статусов и результатов). Адрес задаётся переменной
`REDIS_URL=redis://redis:6379/0`. В Docker Compose Redis вынесен в отдельный
сервис с healthcheck `redis-cli ping`.

## Celery

Файл `worker/celery_app.py` создаёт экземпляр Celery с broker и backend на Redis:

```python
celery = Celery("lab3", broker=REDIS_URL, backend=REDIS_URL,
                include=["worker.tasks"])
```

## Worker

Контейнер `celery_worker` запускает исполнителя:

```bash
celery -A worker.celery_app.celery worker --loglevel=info
```

Задачи (`worker/tasks.py`):

- `parse_url_task(url)` — получает URL, парсит, сохраняет и возвращает результат
  (переиспользует `parse_and_save`);
- `periodic_test_parse()` — тестовый парсинг для периодического запуска.

## Periodic tasks

Контейнер `celery_beat` запускает планировщик:

```bash
celery -A worker.celery_app.celery beat --loglevel=info
```

В `celery.conf.beat_schedule` настроена периодическая задача с интервалом 300
секунд (каждые 5 минут):

```python
celery.conf.beat_schedule = {
    "periodic-test-parse-every-5-min": {
        "task": "worker.tasks.periodic_test_parse",
        "schedule": 300.0,
    },
}
```

Beat ставит задачу в очередь по расписанию, а исполняет её обычный `celery_worker`.
