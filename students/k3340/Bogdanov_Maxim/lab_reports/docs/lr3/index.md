# Лабораторная работа 3

В третьей лабораторной приложение из ЛР1 и парсер из ЛР2 собраны в Docker Compose. Дополнительно добавлен запуск парсинга через очередь Celery и Redis.

## Состав

В `docker-compose.yml` описаны шесть сервисов:

| Сервис | Назначение |
| --- | --- |
| `api` | основное FastAPI-приложение Personal Finance API |
| `parser` | отдельный HTTP-сервис парсера |
| `postgres` | база данных PostgreSQL |
| `redis` | брокер сообщений и backend результатов Celery |
| `migrator` | применение Alembic-миграций перед запуском приложения |
| `celery-worker` | обработчик фоновых задач парсинга |

В качестве базовых образов используются `postgres:18-alpine` и `redis:8-alpine`. Порты сервисов привязаны к `127.0.0.1`: API доступен на `8000`, parser-service на `8001`, PostgreSQL на `5433`, Redis на `6380`. Такая схема оставляет сервисы удобными для локальной проверки и не публикует их во внешнюю сеть.

У PostgreSQL 18 volume подключён к `/var/lib/postgresql`. В новых официальных образах данные размещаются в каталоге с номером major-версии, поэтому такой mount корректнее, чем старый вариант `/var/lib/postgresql/data`.

## Docker

Для API и worker используется Dockerfile:

```text
Lr3/docker/api.Dockerfile
```

Он устанавливает зависимости ЛР1 и запускает приложение из `Lr1/app`.

Для parser-service используется отдельный Dockerfile:

```text
Lr3/docker/parser.Dockerfile
```

Этот контейнер устанавливает зависимости ЛР1 и ЛР2, потому что parser-service использует код парсинга из `Lr2/task2`.

Запуск:

```bash
cd students/k3340/Bogdanov_Maxim/Lr3
docker compose up --build
```

Swagger UI доступен по адресу:

```text
http://localhost:8000/docs
```

Для Postman подготовлена коллекция:

```text
Lr3/postman/Lab3_Docker_Parser.postman_collection.json
```

Перед запуском API и parser-service выполняется миграция:

```bash
alembic upgrade head
```

Миграция вынесена в отдельный сервис `migrator`. После её успешного завершения запускаются остальные контейнеры, которым нужна готовая схема базы данных.

## Parser-Service

Parser-service находится в:

```text
Lr3/parser_service/app.py
```

Он предоставляет два endpoint’а:

| Метод | Endpoint | Назначение |
| --- | --- | --- |
| `GET` | `/health` | проверка состояния сервиса |
| `POST` | `/parse` | загрузить страницу, извлечь `<title>`, сохранить результат |

Пример запроса:

```bash
curl -X POST http://localhost:8001/parse \
  -H "Content-Type: application/json" \
  -d '{"url":"https://data.worldbank.org/"}'
```

Пример ответа:

```json
{
  "url": "https://data.worldbank.org/",
  "title": "World Bank Open Data | Data",
  "approach": "http-service",
  "page_id": 1
}
```

## Интеграция с API

В основное FastAPI-приложение добавлен роутер:

```text
Lr1/app/api/routers/parser.py
```

Синхронный endpoint:

| Метод | Endpoint | Назначение |
| --- | --- | --- |
| `POST` | `/parser/parse` | вызвать parser-service и вернуть результат клиенту |

Endpoint защищён JWT-авторизацией, как остальные пользовательские ручки ЛР1.

Пример:

```bash
TOKEN=$(curl -sS -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"lab3.$(date +%s)@example.com\",\"full_name\":\"Maxim Bogdanov\",\"password\":\"strong-password\"}" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
```

```bash
curl -X POST http://localhost:8000/parser/parse \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.bankofengland.co.uk/statistics"}'
```

API обращается к parser-service по внутреннему адресу Docker-сети:

```text
http://parser:8001
```

Этот адрес задаётся через переменную окружения:

```text
PARSER_SERVICE_URL=http://parser:8001
```

## Очередь Celery

Для фонового запуска парсинга добавлены:

```text
Lr1/app/tasks/parser.py
```

и сервис `celery-worker` в Docker Compose.

Endpoint’ы очереди:

| Метод | Endpoint | Назначение |
| --- | --- | --- |
| `POST` | `/parser/tasks` | поставить задачу парсинга в очередь |
| `GET` | `/parser/tasks/{task_id}` | получить статус и результат задачи |

Создание задачи:

```bash
curl -X POST http://localhost:8000/parser/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.investing.com/"}'
```

Ответ:

```json
{
  "task_id": "fb3d5d3f-...",
  "status": "PENDING"
}
```

Проверка статуса:

```bash
curl http://localhost:8000/parser/tasks/fb3d5d3f-... \
  -H "Authorization: Bearer $TOKEN"
```

Когда задача завершена, API возвращает результат parser-service.

В коллекции Postman последний запрос повторяет проверку статуса до завершения задачи и валидирует, что в ответе есть заголовок страницы.

## База данных

Для результатов парсинга добавлена миграция:

```text
Lr1/alembic/versions/20260920_02_parsed_pages.py
```

Таблица `parsed_pages` хранит:

| Поле | Назначение |
| --- | --- |
| `id` | идентификатор записи |
| `owner_id` | ссылка на служебного пользователя parser-service |
| `url` | URL страницы |
| `title` | найденный заголовок |
| `approach` | способ запуска парсера |
| `host` | домен страницы |
| `parsed_at` | время сохранения |

В ЛР2 данные могли сохраняться в локальную SQLite-базу для быстрой проверки. В ЛР3 parser-service получает `LR2_DATABASE_URL`, который указывает на PostgreSQL из Docker Compose.

Перед загрузкой страницы проверяется URL: разрешены только внешние `http` и `https` адреса, локальные и внутренние адреса Docker-сети отклоняются.

## Проверка

Локальные тесты:

```bash
cd students/k3340/Bogdanov_Maxim/Lr1
PYTHONPATH=. python3 -m pytest -q
```

Результат:

```text
15 passed
```

Parser-service:

```bash
cd students/k3340/Bogdanov_Maxim/Lr3
PYTHONPATH=../Lr2:. JWT_SECRET_KEY=test_secret_with_enough_length_for_labs LR2_DATABASE_URL=sqlite+pysqlite:///:memory: python3 -m pytest -q
```

Результат:

```text
3 passed
```

ЛР2 после интеграции с общей моделью `ParsedPage`:

```bash
cd students/k3340/Bogdanov_Maxim/Lr2
PYTHONPATH=. python3 -m pytest -q
```

Результат:

```text
6 passed
```

Docker Compose проверен командами:

```bash
docker compose config
docker compose build api parser
```

После этого контейнеры поднимались через `docker compose up -d`. Проверялись регистрация пользователя, Swagger UI, синхронный вызов `/parser/parse` и задача Celery через `/parser/tasks`.

## Вывод

В этой лабораторной приложение стало ближе к реальной backend-схеме: основной API не выполняет парсинг сам, а обращается к отдельному сервису. Для коротких запросов доступен синхронный вызов, а для фонового выполнения используется Celery worker и Redis. Все сервисы запускаются одной командой через Docker Compose.
