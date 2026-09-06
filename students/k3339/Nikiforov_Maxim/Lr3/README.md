# Лабораторная работа 3 — Docker, parser-service, Celery и Redis

## Состав оркестра

| Сервис | Назначение |
|---|---|
| `db` | PostgreSQL с моделью Lr1 |
| `migrate` | однократно выполняет Alembic `upgrade head` |
| `parser` | отдельное FastAPI-приложение, парсит URL и сохраняет заголовок |
| `api` | публичный gateway: прямой HTTP-вызов или постановка в очередь |
| `redis` | broker сообщений и backend результатов Celery |
| `worker` | забирает задачи, запускает parser use case |
| `beat` | публикует периодические задачи по расписанию |

## Запуск

```bash
cp .env.example .env
docker compose up --build
```

Проверка прямого вызова:

```bash
curl -X POST http://localhost:8000/api/v1/parser/direct \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://example.com"}'
```

Проверка очереди:

```bash
curl -X POST http://localhost:8000/api/v1/parser/tasks \
  -H 'Content-Type: application/json' \
  -d '{"url":"https://example.com"}'

curl http://localhost:8000/api/v1/parser/tasks/<task_id>
```

API документация: <http://localhost:8000/docs>. Внутренний parser Swagger: <http://localhost:8001/docs>.

## Потоки выполнения

Прямой запрос:

```text
Client -> API -> HTTP -> parser-service -> website -> PostgreSQL -> API -> Client
```

Фоновый запрос:

```text
Client -> API -> Redis -> 202 + task_id
                       -> Celery worker -> website -> PostgreSQL
Client -> status endpoint -> Redis result backend
```

Периодический запрос:

```text
Celery beat --по расписанию--> Redis --> worker --> parse_url task
```

Список URL для расписания задаётся `PERIODIC_URLS`. Каждый час beat ставит их в очередь. Ежедневно в 03:00 удаляются результаты старше 30 дней.
