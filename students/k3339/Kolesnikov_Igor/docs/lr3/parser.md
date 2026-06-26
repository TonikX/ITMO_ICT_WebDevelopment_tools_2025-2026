# Парсер

## parser_service

Отдельный микросервис FastAPI (`parser_service/main.py`), запускается на порту
8001. Логика парсинга вынесена в `parser_service/parser.py` и переиспользуется как
HTTP-сервисом, так и Celery-задачей.

Функция `parse_and_save(url)`:

1. скачивает страницу (`requests`);
2. извлекает `<title>` (`BeautifulSoup`);
3. сохраняет `url`, `title`, `created_at` в таблицу `parsedpage`;
4. возвращает результат.

## Эндпоинты

| Сервис | Метод | Путь | Описание |
|--------|-------|------|----------|
| parser | POST | `/parse` | принять `{url}`, распарсить, сохранить, вернуть результат |
| parser | GET | `/health` | проверка состояния |
| fastapi | POST | `/parse-url` | синхронный вызов парсера по HTTP |
| fastapi | POST | `/parse-url-async` | постановка задачи в очередь Celery |
| fastapi | GET | `/tasks/{task_id}` | статус и результат задачи |
| fastapi | GET | `/pages` | список сохранённых результатов из PostgreSQL |

### Пример

```http
POST /parse        (parser_service, 8001)
{ "url": "https://python.org" }
```
```json
{ "id": 1, "url": "https://python.org",
  "title": "Welcome to Python.org", "created_at": "..." }
```

## Взаимодействие сервисов

```
client → fastapi POST /parse-url → httpx → parser POST /parse → PostgreSQL
                                                          ↓
                                              результат возвращается клиенту
```

Основной сервис не выполняет парсинг сам, а проксирует запрос в `parser_service`
через `httpx` (`fastapi_app/services/parser_client.py`, адрес из переменной
`PARSER_URL=http://parser:8001`). Это даёт слабую связанность и возможность
масштабировать парсер независимо.
