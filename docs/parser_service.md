# Сервис парсера

## Идея

Отдельное маленькое FastAPI-приложение в папке `parser_service/`. Оно одно умеет: принять URL, скачать страницу, вытащить `<title>`, сохранить в БД.

Логику брал из второй лабораторной (парсинг сайтов), но переписал под async и HTTP API.

## Endpoint

**`POST /parse`**

Тело запроса:

```json
{
  "url": "https://example.com"
}
```

Ответ:

```json
{
  "message": "Parsing completed",
  "url": "https://example.com/",
  "title": "Example Domain",
  "page_id": 1
}
```

Схемы: `ParseRequest` и `ParseResponse` в `parser_service/schemas.py`.

## Как работает внутри

1. `httpx.AsyncClient` асинхронно качает страницу (таймаут 10 секунд).
2. `BeautifulSoup` ищет тег `<title>`.
3. Запись в таблицу `page` через `AsyncSession` и SQLModel.
4. При ошибке сети — `HTTPException` с кодом 502.

Код: `parser_service/main.py`.

## База данных

Модель `Page` в `parser_service/models.py`:

| Поле | Тип |
|------|-----|
| `id` | первичный ключ |
| `url` | адрес страницы |
| `title` | заголовок |
| `created_at` | время парсинга |

Таблица создаётся при старте (`init_db` в lifespan), если её ещё нет.

## Подключение к PostgreSQL

`parser_service/connection.py` — тот же подход, что в api:

- `DB_URL` из окружения
- драйвер `asyncpg`
- `create_async_engine` + `AsyncSession`

## Запуск отдельно (без Docker)

```bash
export DB_URL=postgresql+asyncpg://postgres:PASSWORD@localhost:5432/teamfinder_db
uvicorn parser_service.main:app --port 8001 --reload
```

Документация: [http://127.0.0.1:8001/docs](http://127.0.0.1:8001/docs)

## Dockerfile

Сборка из корня репозитория:

```bash
docker build -f parser_service/Dockerfile -t teamfinder-parser .
```

В compose сервис называется `parser`, внутри сети доступен как `http://parser:8001`.
