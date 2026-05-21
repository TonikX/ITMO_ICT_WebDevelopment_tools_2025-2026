# Запуск и проверка

## Быстрый старт (Docker)

```bash
git checkout lab-3
cp .env.example .env
docker compose up --build
```

Подождать, пока в логах появятся `Application startup complete` (api, parser) и `celery@... ready` (worker).

## Адреса

| Сервис | URL |
|--------|-----|
| API Swagger | http://127.0.0.1:8000/docs |
| Parser Swagger | http://127.0.0.1:8001/docs |
| API корень | http://127.0.0.1:8000/ |

## Чек-лист проверки

### 1. API жив

```bash
curl http://127.0.0.1:8000/
```

Ожидание: текст «Платформа поиска людей в команду».

### 2. Parser напрямую

```bash
curl -X POST http://127.0.0.1:8001/parse \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

### 3. Синхронный парсинг через API

```bash
curl -X POST http://127.0.0.1:8000/parse/ \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

Должны прийти `title` и `page_id`.

### 4. Постановка задачи в очередь

```bash
curl -X POST http://127.0.0.1:8000/parse/async \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.python.org"}'
```

Ответ вида:

```json
{"task_id":"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx","state":"pending"}
```

### 5. Статус задачи

Подставить `task_id` из прошлого шага:

```bash
curl http://127.0.0.1:8000/parse/tasks/<task_id>
```

Сначала может быть `pending` или `started`, потом `success` с `result`.

### 6. База данных

В PostgreSQL должна появиться таблица `page` с распарсенными URL (если смотреть через psql или DBeaver).

## MkDocs

```bash
pip install mkdocs-material
mkdocs serve
```

Сайт откроется на [http://127.0.0.1:8000](http://127.0.0.1:8000) — **если** api не занял порт. При конфликте:

```bash
mkdocs serve -a 127.0.0.1:8002
```

## Типичные проблемы

| Симптом | Что проверить |
|---------|----------------|
| api не стартует, ошибка `greenlet` | `pip install -r requirements.txt`, в файле есть `greenlet` |
| 503 на `/parse/async` | поднят ли `redis`, совпадает ли `REDIS_URL` |
| 503 на `/parse/` | запущен ли `parser`, верный ли `PARSER_URL` |
| Connection refused к `db` | compose целиком поднят, `db` healthy |
| Порт занят | `lsof -i :8000`, остановить старый uvicorn |

## Локально без Docker

В `.env` заменить хосты:

```env
DB_URL=postgresql+asyncpg://postgres:PASSWORD@localhost:5432/teamfinder_db
PARSER_URL=http://127.0.0.1:8001
REDIS_URL=redis://127.0.0.1:6379/0
```

Поднять PostgreSQL и Redis самостоятельно, затем parser, worker и api в отдельных терминалах (см. [Celery](celery.md)).
