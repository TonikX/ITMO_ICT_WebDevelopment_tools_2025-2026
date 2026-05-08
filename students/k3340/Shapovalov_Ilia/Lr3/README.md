# Лабораторная работа 3

Тема: Docker, FastAPI, источник данных и очередь задач.

## Архитектура

```text
src/time_manager_lab3/
├── domain          # модели результата парсинга
├── application     # use cases для HTTP-вызова и постановки задач
├── infra           # PostgreSQL, Redis/Celery, parser client
└── presentation    # FastAPI приложения api и parser
```

## Что реализовано

- основной FastAPI-сервис `api`;
- отдельный FastAPI-сервис `parser`;
- PostgreSQL для хранения результатов парсинга;
- HTTP-вызов парсера из основного API;
- Redis как брокер задач;
- Celery worker для фонового парсинга;
- Dockerfile и `docker-compose.yml` для всех сервисов;
- `uv`, `ruff`, `mypy`, `pytest`;
- MkDocs-документация.

## Запуск

```bash
uv sync
docker compose up --build -d
```

Основной API:

```text
http://localhost:8003
```

Parser API:

```text
http://localhost:8004
```

## HTTP-вызов парсера

```bash
curl -X POST http://localhost:8003/parse/direct \
  -H 'Content-Type: application/json' \
  -d '{"url": "https://example.com"}'
```

## Вызов через очередь

```bash
curl -X POST http://localhost:8003/parse/queued \
  -H 'Content-Type: application/json' \
  -d '{"url": "https://example.org"}'
```

Проверить статус задачи:

```bash
curl http://localhost:8003/tasks/<task_id>
```

Посмотреть сохраненные страницы:

```bash
curl http://localhost:8003/pages
```

## Проверки

```bash
uv run ruff format .
uv run ruff check .
uv run mypy src tests
uv run pytest -q
```

## Документация

```bash
uv run mkdocs serve
```

