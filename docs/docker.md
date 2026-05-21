# Docker и Docker Compose

## Зачем Docker в этой лабе

Раньше api, PostgreSQL и парсер поднимались по отдельности и легко забыть одну зависимость. Compose описывает всё в одном файле: поднял — и шесть сервисов в одной сети.

## Образы

### API, worker, beat — `Dockerfile` в корне

- Базовый образ: `python:3.12-slim`
- Ставятся зависимости из `requirements.txt`
- Копируются `app/` и `celery_app/`
- Запуск api: `uvicorn app.main:app --host 0.0.0.0 --port 8000`

Один образ на три роли — отличается только `command` в compose.

### Parser — `parser_service/Dockerfile`

- Те же зависимости (общий `requirements.txt`)
- Копируется только `parser_service/`
- Порт **8001**, чтобы не пересечься с api

## docker-compose.yml

| Сервис | Порт наружу | Зависимости |
|--------|-------------|-------------|
| `db` | — | volume `postgres_data` |
| `redis` | — | healthcheck `redis-cli ping` |
| `parser` | 8001 | `db` healthy |
| `celery_worker` | — | `db`, `redis`, `parser` |
| `celery_beat` | — | `redis`, `parser` |
| `api` | 8000 | `db`, `parser`, `redis` |

PostgreSQL хранит данные в volume — после `docker compose down` данные не пропадают, пока не удалить volume вручную.

## .env

Пример в `.env.example`:

```env
POSTGRES_PASSWORD=changeme
DB_URL=postgresql+asyncpg://postgres:changeme@db:5432/teamfinder_db
SECRET_KEY=change-me-to-random-string
PARSER_URL=http://parser:8001
REDIS_URL=redis://redis:6379/0
PARSER_HEALTH_CHECK_INTERVAL_SECONDS=300
```

Пароли в код не зашиты — только через env.

## Запуск

```bash
cp .env.example .env
docker compose up --build
```

Остановка:

```bash
docker compose down
```

Полная очистка с данными БД:

```bash
docker compose down -v
```

## Что я проверял

- `docker compose config` — YAML валиден (нужен установленный compose-плагин).
- После `up` в логах у api есть `Application startup complete`, у worker — `celery@... ready`.

Если api падает с ошибкой про `greenlet` — в `requirements.txt` должен быть пакет `greenlet` (нужен для async SQLAlchemy).

## .dockerignore

В образ не попадают `.env`, venv, `site/`, артефакты старых лаб — сборка быстрее и без случайных секретов.
