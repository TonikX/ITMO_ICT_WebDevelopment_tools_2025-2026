# Вызов парсера из основного API

## Задача из лабы

Клиент стучится в **api**, а api уже решает, как достучаться до parser. Парсер не торчит наружу как обязательная точка входа для фронта.

## Роутер `app/routers/parse.py`

Вся логика общения с parser вынесена в `app/services/parser.py`, чтобы роутер оставался тонким.

### `POST /parse/` — синхронный прокси

1. Клиент шлёт `{"url": "https://..."}`.
2. `fetch_parsed_page()` через `httpx.AsyncClient` вызывает `POST {PARSER_URL}/parse`.
3. Ответ parser отдаётся клиенту как есть.

Если parser лежит — api вернёт 503 или пробросит код ошибки parser.

### `POST /parse/async` — в очередь

1. Клиент шлёт тот же JSON.
2. `parse_url_task.delay(url)` кладёт задачу в Redis.
3. Сразу ответ: `{"task_id": "...", "state": "pending"}` — без ожидания парсинга.

### `GET /parse/tasks/{task_id}` — статус

Возвращает:

| Поле | Когда |
|------|--------|
| `state` | `pending`, `started`, `success`, `failure` |
| `result` | при успехе — тот же объект, что у parser |
| `error` | при ошибке задачи |

Чтение статуса из Redis идёт через `asyncio.to_thread`, чтобы не блокировать event loop FastAPI.

## Переменная `PARSER_URL`

В Docker:

```env
PARSER_URL=http://parser:8001
```

Локально без compose:

```env
PARSER_URL=http://127.0.0.1:8001
```

**Важно:** в контейнере api нельзя писать `localhost:8001` — это будет сам контейнер api, а не parser.

## Пример через curl

```bash
curl -X POST http://127.0.0.1:8000/parse/ \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

Ожидаемый ответ — JSON с `title` и `page_id`.

## Async БД в api

Эндпоинты парсинга **не ходят** в PostgreSQL напрямую — только HTTP к parser (и Celery для async-варианта). Остальные роутеры api (users, projects и т.д.) работают с БД через `AsyncSession` и `await`.

## Swagger

После запуска api все три метода видны в группе **Parser** на [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).
