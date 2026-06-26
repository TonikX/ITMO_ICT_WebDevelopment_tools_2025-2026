# Docker

## Описание

Каждый сервис упакован в контейнер. Используется официальный образ
`python:3.12-slim`. Переменная `PYTHONPATH=/app` позволяет всем сервисам
импортировать общие модули (`fastapi_app.database.connection`,
`parser_service.parser`, `worker.*`).

## Dockerfile

### Dockerfile.fastapi

```dockerfile
FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONPATH=/app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "fastapi_app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Этот же образ переиспользуется контейнерами `celery_worker` и `celery_beat` —
меняется только команда запуска (`celery ... worker` / `celery ... beat`).

### Dockerfile.parser

Аналогичен, но запускает сервис парсера:

```dockerfile
CMD ["uvicorn", "parser_service.main:app", "--host", "0.0.0.0", "--port", "8001"]
```

## docker-compose

`docker-compose.yml` описывает все сервисы, общую сеть `lab3net`, именованный
volume `pgdata` для PostgreSQL и зависимости через `depends_on` с `healthcheck`:

- `postgres` — проверка `pg_isready`;
- `redis` — проверка `redis-cli ping`.

Сервисы, зависящие от БД и брокера, стартуют только после их готовности
(`condition: service_healthy`).

## Контейнеры

```
postgres → (healthy) ┐
redis    → (healthy) ┤→ parser → fastapi
                     ├→ celery_worker
                     └→ celery_beat
```

Сборка и запуск:

```bash
docker compose up -d --build
docker compose ps
docker compose down        # данные в volume сохраняются
```
