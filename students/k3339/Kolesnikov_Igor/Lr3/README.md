# Лабораторная работа №3. Docker, источники данных и очереди

Микросервисная система: основной FastAPI, отдельный сервис парсера, PostgreSQL,
Redis и Celery (worker + beat) — всё в Docker Compose.

- основной сервис (на базе ЛР1) — приём запросов, интеграция;
- `parser_service` (на базе ЛР2) — скачивание страницы и сохранение результата;
- асинхронная обработка через очередь Celery + Redis.

## Структура

```
Lr3/
├── fastapi_app/
│   ├── api/routes.py            # /parse-url, /parse-url-async, /tasks/{id}, /pages
│   ├── services/parser_client.py# HTTP-клиент к parser_service
│   ├── database/connection.py   # engine, ParsedPage, init_db
│   └── main.py
├── parser_service/
│   ├── parser.py                # скачивание + title + сохранение
│   └── main.py                  # POST /parse
├── worker/
│   ├── celery_app.py            # Celery + Redis + beat_schedule
│   └── tasks.py                 # parse_url_task, periodic_test_parse
├── docker/
├── docs/report.md
├── Dockerfile.fastapi
├── Dockerfile.parser
├── docker-compose.yml
├── requirements.txt
└── README.md
```

## Установка Docker

Установить **Docker Desktop** (macOS/Windows) или Docker Engine + Compose plugin
(Linux). Проверка:

```bash
docker --version
docker compose version
```

## Сборка контейнеров

```bash
cd Lr3
docker compose build
```

## Запуск docker-compose

```bash
docker compose up -d --build      # поднять всё в фоне
docker compose ps                 # статусы сервисов
docker compose logs -f fastapi    # логи сервиса
docker compose down               # остановить (данные в volume сохраняются)
docker compose down -v            # остановить и удалить volume БД
```

## Описание сервисов

| Сервис | Порт | Назначение |
|--------|------|-----------|
| postgres | 5432 | БД, volume `pgdata` |
| redis | 6379 | broker и backend Celery |
| parser | 8001 | микросервис парсера |
| fastapi | 8000 | основное приложение |
| celery_worker | — | исполнитель задач очереди |
| celery_beat | — | планировщик периодических задач |

## Работа parser_service

`POST http://localhost:8001/parse` с телом `{"url": "https://python.org"}` —
скачивает страницу, извлекает `<title>`, сохраняет в PostgreSQL и возвращает
`{id, url, title, created_at}`. Swagger: http://localhost:8001/docs

## Работа Celery

- `worker/celery_app.py` — экземпляр Celery (broker/backend = Redis);
- `worker/tasks.py` — `parse_url_task` (парсинг из очереди) и
  `periodic_test_parse` (периодическая).

Запуск воркера и планировщика выполняется автоматически контейнерами
`celery_worker` и `celery_beat`. Вручную:

```bash
celery -A worker.celery_app.celery worker --loglevel=info
celery -A worker.celery_app.celery beat --loglevel=info
```

## Работа Redis

Redis хранит очередь задач (broker) и их статусы/результаты (backend).
Адрес задаётся переменной `REDIS_URL=redis://redis:6379/0`.

## Запуск очередей и проверка задач

Синхронный парсинг (через parser_service по HTTP):

```bash
curl -X POST localhost:8000/parse-url \
  -H 'Content-Type: application/json' -d '{"url":"https://python.org"}'
```

Асинхронный парсинг (через очередь Celery):

```bash
# поставить задачу
curl -X POST localhost:8000/parse-url-async \
  -H 'Content-Type: application/json' -d '{"url":"https://fastapi.tiangolo.com"}'
# -> {"task_id": "...", "status": "queued"}

# проверить статус и результат
curl localhost:8000/tasks/<task_id>
```

Сохранённые страницы: `curl localhost:8000/pages`.

## Swagger

- Основной сервис: http://localhost:8000/docs
- Парсер: http://localhost:8001/docs

Подробное описание архитектуры и сравнение подходов — в
[docs/report.md](docs/report.md).
