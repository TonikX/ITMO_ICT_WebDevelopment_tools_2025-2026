# Лабораторная работа 3

**Выполнил:** Никифоров Максим, группа K3339  
**Тема:** упаковка FastAPI и парсера в Docker, HTTP-вызов парсера и фоновая очередь Celery/Redis.

## Архитектура

Приложение состоит из отдельных контейнеров, описанных в `docker-compose.yml`:

| Сервис | Назначение |
|---|---|
| `db` | PostgreSQL и таблица результатов `parsed_pages` |
| `migrate` | однократно выполняет `alembic upgrade head` из ЛР1 |
| `parser` | внутреннее FastAPI-приложение, загружает страницу и сохраняет заголовок |
| `api` | публичный FastAPI gateway для прямого и фонового запуска |
| `redis` | брокер очереди и хранилище результатов Celery |
| `worker` | получает задачу из Redis и выполняет парсинг |
| `beat` | ставит периодические задачи по расписанию |

```text
Прямой вызов:
Client → API → HTTP → parser-service → сайт → PostgreSQL → Client

Фоновый вызов:
Client → API → Redis → Worker → сайт → PostgreSQL
             ↘ task_id; статус читается из Redis ↗
```

`Dockerfile.api` собирает публичный API, `Dockerfile.parser` используется парсером, worker и beat. Внутри сети Compose сервисы обращаются друг к другу по DNS-именам `parser`, `db`, `redis`. Named volume `lr3_pgdata` сохраняет PostgreSQL после пересоздания контейнеров.

## API

| Метод и путь | Назначение |
|---|---|
| `GET /health` | состояние публичного API |
| `POST /api/v1/parser/direct` | дождаться HTTP-ответа parser-service и вернуть результат |
| `POST /api/v1/parser/tasks` | поставить Celery-задачу и сразу вернуть `202` и `task_id` |
| `GET /api/v1/parser/tasks/{task_id}` | получить `PENDING/STARTED/SUCCESS/FAILURE` и результат |
| `GET parser:8001/health` | внутренний health-check парсера |
| `POST parser:8001/parse` | внутренний парсинг и сохранение в PostgreSQL |

Пример постановки задачи:

```json
POST /api/v1/parser/tasks
{"url": "https://example.com"}
```

```json
HTTP 202
{"task_id": "...", "status": "PENDING"}
```

Parser проверяет, что URL использует HTTP(S), запрещает private/loopback/link-local адреса, проверяет перенаправления, использует таймаут и ограничивает страницу размером 2 МБ. Затем BeautifulSoup извлекает `<title>`, а psycopg выполняет `INSERT` в `parsed_pages`.

## Очередь и периодические задачи

Celery API публикует сообщение в Redis, а worker выполняет `parse_url_task`. При сетевой ошибке настроены до трёх повторов с backoff. Celery Beat каждый час ставит парсинг адресов из `PERIODIC_URLS`, а ежедневно в 03:00 запускает удаление результатов старше 30 дней.

Преимущество фонового endpoint — HTTP-клиент не ждёт медленный сайт. Недостатки — отдельная инфраструктура, eventual consistency и необходимость учитывать повторное выполнение задач.

## Запуск

```bash
cp .env.example .env
docker compose up --build
```

Публичный Swagger UI: `http://localhost:8000/docs`. Внутренний Swagger парсера: `http://localhost:8001/docs`.

