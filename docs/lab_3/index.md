# Лабораторная работа 3. Docker, источники данных и очереди

## Цель

Упаковать BookCrossing API из первой лабораторной работы в Docker, вынести парсер в
отдельный сервис и добавить фоновый запуск парсинга через Celery + Redis.

Код расположен в `students/k3339/Tsatinyan_Artem/Lr3`.

## Архитектура

| Компонент | Описание |
| --- | --- |
| `api_service` | Основное FastAPI-приложение BookCrossing, Alembic-миграции и endpoints интеграции с парсером. |
| `parser_service` | Отдельный FastAPI-сервис, который принимает URL, скачивает HTML, извлекает `<title>` и сохраняет результат в `books`. |
| `db` | PostgreSQL с базой `bookcrossing_lab3`. |
| `redis` | Брокер сообщений и backend результатов Celery. |
| `celery_worker` | Фоновый обработчик задач, который вызывает parser-service. |

## Docker

Запуск всей лабораторной:

```bash
cd students/k3339/Tsatinyan_Artem/Lr3
docker compose up --build
```

Порты:

| Сервис | URL |
| --- | --- |
| Основное API | `http://localhost:8000/docs` |
| Parser service | `http://localhost:8001/docs` |
| PostgreSQL | `localhost:5432` |
| Redis | `localhost:6379` |

При запуске контейнер `api` выполняет `alembic upgrade head`, поэтому таблицы
создаются автоматически перед стартом FastAPI.

## Прямой вызов парсера

Endpoint:

```http
POST /parser/parse
```

Пример:

```bash
curl -X POST http://localhost:8000/parser/parse \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"https://example.com/\"}"
```

Поток выполнения:

1. Клиент отправляет URL в основное API.
2. API отправляет HTTP-запрос в контейнер `parser`.
3. `parser` загружает страницу, извлекает заголовок и сохраняет запись в `books`.
4. API возвращает клиенту результат с `book_id`, `title`, `author` и временем выполнения.

## Вызов через очередь

Постановка задачи:

```http
POST /parser/parse/queue
```

Пример:

```bash
curl -X POST http://localhost:8000/parser/parse/queue \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"https://www.python.org/\"}"
```

API возвращает:

```json
{
  "task_id": "task-uuid",
  "status": "PENDING",
  "message": "Parsing task accepted"
}
```

Проверка статуса:

```http
GET /parser/parse/queue/{task_id}
```

Когда worker завершает работу, ответ содержит поле `result` с сохраненным `book_id`.

## Результат

В лабораторной реализованы все три подзадачи:

| Требование | Где реализовано |
| --- | --- |
| Dockerfile для FastAPI | `api_service/Dockerfile` |
| Dockerfile для парсера | `parser_service/Dockerfile` |
| Docker Compose | `docker-compose.yml` |
| HTTP-вызов парсера из FastAPI | `api_service/app/api/parser.py` |
| Celery + Redis очередь | `api_service/app/tasks.py`, сервисы `redis` и `celery_worker` |
| Запись результатов в БД | `parser_service/app/storage.py` |

## Проверка

Команды проверки:

```bash
python -m compileall students/k3339/Tsatinyan_Artem/Lr3
docker compose -f students/k3339/Tsatinyan_Artem/Lr3/docker-compose.yml config
docker compose -f students/k3339/Tsatinyan_Artem/Lr3/docker-compose.yml build
docker compose -f students/k3339/Tsatinyan_Artem/Lr3/docker-compose.yml up -d
```

Результат запуска контейнеров:

| Контейнер | Статус |
| --- | --- |
| `lr3_bookcrossing_db` | `healthy` |
| `lr3_redis` | `healthy` |
| `lr3_parser_service` | `up` |
| `lr3_fastapi` | `up` |
| `lr3_celery_worker` | `up` |

Результат прямого HTTP-вызова:

```json
{
  "book_id": 1,
  "url": "https://example.com/",
  "title": "Example Domain",
  "author": "example.com",
  "elapsed_seconds": 0.443324
}
```

Результат Celery-задачи:

```json
{
  "task_id": "749bed22-2d52-4363-b318-c81283fc6f3a",
  "status": "SUCCESS",
  "result": {
    "book_id": 2,
    "url": "https://www.python.org/",
    "title": "Welcome to Python.org",
    "author": "www.python.org",
    "elapsed_seconds": 0.501414
  }
}
```
