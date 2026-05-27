# Лабораторная работа 3

Docker-оркестрация FastAPI (ЛР1), PostgreSQL и парсера (ЛР2) с синхронным HTTP-вызовом и асинхронной очередью Celery + Redis.

## Структура

- `api/` — основное FastAPI-приложение (Time Manager) + эндпоинты парсинга + Celery
- `parser/` — отдельный FastAPI-сервис парсера (`POST /parse`)
- `docker-compose.yml` — сервисы: `db`, `redis`, `parser`, `api`, `celery_worker`

## Быстрый старт

```bash
cd students/K3340/Korolkov_Artem/Lr3
docker compose up --build
```

После запуска:

- API: http://localhost:8000/docs
- Parser: http://localhost:8001/docs
- Redis: localhost:6379
- PostgreSQL: localhost:5432

## Эндпоинты парсинга (API)

| Метод | Путь | Описание |
|-------|------|----------|
| POST | `/parse/sync?url=...` | Синхронный вызов парсера (задание 2) |
| POST | `/parse/async?url=...` | Постановка задачи в Celery (задание 3) |
| GET | `/parse/async/{task_id}` | Статус и результат задачи |

## Примеры запросов

```bash
curl -X POST "http://localhost:8000/parse/sync?url=https://example.com"
curl -X POST "http://localhost:8000/parse/async?url=https://www.python.org"
curl "http://localhost:8000/parse/async/<task_id>"
curl -X POST "http://localhost:8001/parse?url=https://fastapi.tiangolo.com"
```

## Остановка

```bash
docker compose down
docker compose down -v   # с удалением тома БД
```
