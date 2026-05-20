# Лабораторная работа 3. Docker, источники данных и очереди

## Цель

Упаковать приложение BookCrossing из первой лабораторной работы в Docker, вынести парсер
во второй HTTP-сервис и добавить запуск парсинга через очередь Celery + Redis.

## Структура

- `api_service/` - FastAPI-приложение BookCrossing, миграции Alembic и endpoints для парсера.
- `parser_service/` - отдельный FastAPI-сервис, который загружает URL, извлекает `<title>` и сохраняет его в таблицу `books`.
- `docker-compose.yml` - запуск PostgreSQL, Redis, API, parser-service и Celery worker.
- `.env.example` - пример локальных переменных окружения.

## Сервисы Docker Compose

| Сервис | Назначение | Порт |
| --- | --- | --- |
| `db` | PostgreSQL с базой `bookcrossing_lab3` | `5432` |
| `redis` | брокер задач и backend результатов Celery | `6379` |
| `parser` | HTTP-сервис парсинга страниц | `8001 -> 8000` |
| `api` | основное BookCrossing API | `8000 -> 8000` |
| `celery_worker` | обработчик фоновых задач парсинга | внутренний |

## Запуск

```bash
cd students/k3339/Tsatinyan_Artem/Lr3
docker compose up --build
```

При старте `api` выполняет:

```bash
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

После запуска документация доступна по адресу:

- основное API: `http://localhost:8000/docs`
- parser-service: `http://localhost:8001/docs`

## HTTP-вызов парсера

Основное FastAPI-приложение принимает URL от клиента, отправляет его в контейнер
`parser` и возвращает результат:

```bash
curl -X POST http://localhost:8000/parser/parse \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"https://example.com/\"}"
```

Пример ответа:

```json
{
  "book_id": 1,
  "url": "https://example.com/",
  "title": "Example Domain",
  "author": "example.com",
  "elapsed_seconds": 0.321245
}
```

Парсер сохраняет результат в таблицу `books`:

- `title` - заголовок страницы;
- `author` - домен сайта;
- `description` - URL, время парсинга и способ запуска.

## Вызов через очередь

Для фонового запуска используется Redis как брокер и Celery worker как исполнитель.
API только ставит задачу в очередь и сразу возвращает `task_id`:

```bash
curl -X POST http://localhost:8000/parser/parse/queue \
  -H "Content-Type: application/json" \
  -d "{\"url\":\"https://www.python.org/\"}"
```

Проверка статуса:

```bash
curl http://localhost:8000/parser/parse/queue/<task_id>
```

Когда задача завершена, endpoint вернет `result` с теми же данными, что и прямой
HTTP-вызов парсера.

## Особенности реализации

| Подзадача | Решение |
| --- | --- |
| Упаковка FastAPI | `api_service/Dockerfile` устанавливает зависимости, копирует код и запускает миграции перед `uvicorn`. |
| Упаковка парсера | `parser_service/Dockerfile` запускает отдельное приложение FastAPI с endpoint `POST /parse`. |
| База данных | PostgreSQL поднимается отдельным контейнером, схема создается Alembic-миграцией из лабораторной 1. |
| Прямой вызов | `POST /parser/parse` в основном API проксирует запрос в parser-service. |
| Очередь | `POST /parser/parse/queue` создает Celery-задачу, worker вызывает parser-service в фоне. |

## Проверка

Проверены:

- Python-файлы компилируются через `python -m compileall`;
- `docker compose config` успешно читает и нормализует compose-файл.
- `docker compose build` успешно собирает образы `lr3-api`, `lr3-parser` и `lr3-celery_worker`.
- `docker compose up -d` поднимает все сервисы.

Состояние контейнеров после запуска:

| Контейнер | Статус |
| --- | --- |
| `lr3_bookcrossing_db` | `healthy` |
| `lr3_redis` | `healthy` |
| `lr3_parser_service` | `up` |
| `lr3_fastapi` | `up` |
| `lr3_celery_worker` | `up` |

Smoke-test прямого вызова:

```json
{
  "book_id": 1,
  "url": "https://example.com/",
  "title": "Example Domain",
  "author": "example.com",
  "elapsed_seconds": 0.443324
}
```

Smoke-test вызова через Celery:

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
