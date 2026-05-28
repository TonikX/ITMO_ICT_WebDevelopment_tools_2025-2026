# Лабораторная 3

## Тема: Упаковка FastAPI приложения в Docker, работа с источниками данных и очереди

## Цель работы

1. Упаковать FastAPI приложение, базу данных PostgreSQL и парсер данных в Docker-контейнеры.
2. Реализовать HTTP-вызов парсера из основного FastAPI приложения.
3. Настроить асинхронную очередь задач с использованием Celery и Redis для фонового парсинга.

## Подзадача 1: Упаковка FastAPI приложения, базы данных и парсера в Docker

### 1.1 Dockerfile

Файл `Dockerfile` используется для сборки образа как основного FastAPI приложения, так и парсера, Celery воркера и Flower.

```dockerfile
FROM python:3.10-slim as builder

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

FROM python:3.10-slim
COPY --from=builder /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin
COPY . .

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

спользуется многостадийная сборка (builder → финальный образ) для уменьшения размера.

Все зависимости устанавливаются на этапе builder, затем копируются в финальный образ.

Порт 8000 открыт для основного приложения (парсер использует порт 8001, но это переопределяется в docker-compose.yml).

### 1.2 Docker Compose файл

```yaml
services:
  postgres:
    image: postgres:16
    container_name: postgres
    restart: unless-stopped
    ports: ["5432:5432"]
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: hackaton_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  fastapi-app:
    build: .
    container_name: fastapi-app
    restart: unless-stopped
    ports: ["8000:8000"]
    environment:
      - REDIS_URL=redis://redis:6379/0
      - DB_ADMIN=postgresql://postgres:postgres@postgres:5432/hackaton_db
      - JWT_SECRET_KEY=your-secret-key
      - JWT_ALGORITHM=HS256
      - JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
    depends_on:
      redis:
        condition: service_started
      postgres:
        condition: service_healthy
    volumes:
      - .:/app
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --reload

  parser-app:
    build: .
    container_name: parser-app
    restart: unless-stopped
    ports: ["8001:8001"]
    environment:
      DB_ADMIN: postgresql://postgres:postgres@postgres:5432/hackaton_db
    depends_on:
      - postgres
    volumes:
      - .:/app
    command: uvicorn parser_app:app --host 0.0.0.0 --port 8001 --reload

  redis:
    image: redis:7
    container_name: redis
    restart: unless-stopped
    ports: ["6379:6379"]
    command: redis-server --appendonly yes
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5

  celery-worker:
    build: .
    container_name: celery-worker
    restart: unless-stopped
    environment:
      - REDIS_URL=redis://redis:6379/0
      - DB_ADMIN=postgresql://postgres:postgres@postgres:5432/hackaton_db
    depends_on:
      redis:
        condition: service_started
      postgres:
        condition: service_healthy
    volumes:
      - .:/app
    command: celery -A celery_config.celery_app worker --loglevel=info --concurrency=4

  celery-beat:
    build: .
    container_name: celery-beat
    restart: unless-stopped
    environment:
      - REDIS_URL=redis://redis:6379/0
      - DB_ADMIN=postgresql://postgres:postgres@postgres:5432/hackaton_db
    depends_on:
      redis:
        condition: service_started
      postgres:
        condition: service_healthy
    volumes:
      - .:/app
    command: celery -A celery_config.celery_app beat --loglevel=info

  flower:
    build: .
    container_name: flower
    restart: unless-stopped
    ports: ["5555:5555"]
    environment:
      - REDIS_URL=redis://redis:6379/0
      - CELERY_BROKER_URL=redis://redis:6379/0
    depends_on:
      - redis
      - celery-worker
    command: celery -A celery_config.celery_app flower --port=5555

volumes:
  postgres_data:
  redis_data:
```

#### Список сервисов: 
| Сервис | Порт | Назначение | 
| -------|------| ----------|
| postgres | 5431 | База данных |
|  fastapi-app        | 8000 |  Основное FastAPI приложение (хакатон система)           |
| parser-app         | 8001 |  Отдельный сервис парсера           |
|   redis       | 6379 |  Брокер сообщений для Celery           |
|  celery-worker        | -    |  Воркер для выполнения фоновых задач           |
|  celery-beat        | -    |  Планировщик периодических задач           |
| flower         | 5555     |  Мониторинг Celery задач           |

## Подзадача 2: Вызов парсера из FASTAPI

### 2.1 Отдельное приложение парсера

```python
from fastapi import FastAPI, HTTPException
import requests
from typing import Dict, Any
import time
from connection import init_db, get_session
from sqlmodel import select, func
from bs4 import BeautifulSoup
from datetime import datetime
from models import ParsedPage

app = FastAPI()


@app.on_event("startup")
def on_startup():
    init_db()
    print("Parser database initialized")


def parse_and_save(url: str) -> Dict[str, Any]:
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        title = soup.title.string if soup.title else "No title"
        if title:
            title = title.strip()

        with next(get_session()) as session:
            existing = session.exec(
                select(ParsedPage).where(ParsedPage.url == url)
            ).first()

            if existing:
                existing.title = title
                existing.parsed_at = datetime.now()
            else:
                page = ParsedPage(url=url, title=title)
                session.add(page)

            session.commit()

        return {
            "status": "success",
            "url": url,
            "title": title,
            "message": f"Successfully parsed: {title[:50]}..."
        }
    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "url": url,
            "error": str(e),
            "message": f"Failed to parse URL: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "url": url,
            "error": str(e),
            "message": f"Unexpected error: {str(e)}"
        }


@app.get("/")
def read_root():
    return {
        "message": "Web Parser API",
        "endpoints": {
            "parse": "POST /parse - Parse a URL",
            "health": "GET /health - Health check",
            "stats": "GET /stats - Get parsing statistics"
        }
    }


@app.post("/parse")
def parse_url(url: str):

    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url

    result = parse_and_save(url)

    if result["status"] == "error":
        raise HTTPException(status_code=500, detail=result["message"])

    return result


@app.get("/health")
def health_check():
    return {"status": "healthy", "timestamp": time.time()}


@app.get("/stats")
def get_stats():
    try:
        with next(get_session()) as session:
            total = session.exec(select(func.count()).select_from(ParsedPage)).one()

            unique = session.exec(select(func.count(ParsedPage.url))).one()

            recent = session.exec(
                select(ParsedPage).order_by(ParsedPage.parsed_at.desc()).limit(10)
            ).all()

        return {
            "total_parsed": total,
            "unique_urls": unique,
            "recent_parses": [
                {"url": row.url, "title": row.title, "parsed_at": row.parsed_at.isoformat()}
                for row in recent
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database error: {str(e)}")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8001)


```

Создано отдельное FastAPI приложение на порту 8001, которое:

Принимает POST запрос с параметром url

Выполняет парсинг через requests и BeautifulSoup

Сохраняет результат в БД (таблица parsed_pages)

### 2.3 Эндпоинт в основном приложении для синхронного вызова парсера

В main.py добавлен эндпоинт /parse, который через aiohttp отправляет запрос к parser-app:

```python
@app.post("/parse", tags=["Parsing"])
async def parse_url(
    parse_request: ParseRequest,
    current_user: User = Depends(get_current_active_user)
) -> Dict[str, Any]:
    PARSER_SERVICE_URL = "http://parser-app:8001/parse"
    
    async with aiohttp.ClientSession() as session:
        params = {"url": parse_request.url}
        async with session.post(PARSER_SERVICE_URL, params=params, timeout=30) as response:
            result = await response.json()
            return result
```

Особенности:

Используется aiohttp для асинхронного HTTP-запроса.

Запрос направляется по имени сервиса parser-app (работает внутри Docker сети).

Требуется аутентификация (JWT токен).

## Подзадача 3: Вызов парсера через очередь (Celery + Redis)

### 3.1 Настройка Celery

```python
import os
from celery import Celery

from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery_app = Celery(
    "hackathon_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=["celery_tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Europe/Moscow",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,
    task_soft_time_limit=25 * 60,
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=100,
    broker_connection_retry_on_startup=True,
)

celery_app.conf.task_routes = {
    "celery_tasks.parse_url_task": {"queue": "parsing"},
    "celery_tasks.health_check_task": {"queue": "default"},
    "celery_tasks.batch_parse_task": {"queue": "parsing"},
}

celery_app.conf.beat_schedule = {
    "health-check-every-2-min": {
        "task": "celery_tasks.health_check_task",
        "schedule": 120.0,
        "options": {"queue": "default"},
    },
}
```

### 3.2 Celery задачи

```python
import time
import logging
from celery_config import celery_app
from sqlmodel import Session, select
from datetime import datetime

from connection import engine, get_session
from models import ParsedPage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def parse_and_save(url: str) -> dict:
    """Функция парсинга с PostgreSQL"""
    try:
        import requests
        from bs4 import BeautifulSoup

        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        title = soup.title.string if soup.title else "No title"
        if title:
            title = title.strip()

        with Session(engine) as session:
            existing = session.exec(
                select(ParsedPage).where(ParsedPage.url == url)
            ).first()

            if existing:
                existing.title = title
                existing.parsed_at = datetime.now()
            else:
                page = ParsedPage(url=url, title=title)
                session.add(page)

            session.commit()

        return {
            "status": "success",
            "url": url,
            "title": title,
            "message": f"Successfully parsed: {title[:50]}..."
        }

    except requests.exceptions.RequestException as e:
        return {
            "status": "error",
            "url": url,
            "error": str(e),
            "message": f"Failed to parse URL: {str(e)}"
        }
    except Exception as e:
        return {
            "status": "error",
            "url": url,
            "error": str(e),
            "message": f"Unexpected error: {str(e)}"
        }


@celery_app.task(bind=True, name="parse_url_task")
def parse_url_task(self, url: str):
    """Celery task for parsing a URL asynchronously"""
    task_id = self.request.id
    logger.info(f"Task {task_id}: Starting to parse URL: {url}")

    result = parse_and_save(url)
    result["task_id"] = task_id
    result["task_status"] = "completed"
    result["completed_at"] = time.time()

    if result["status"] == "success":
        logger.info(f"Task {task_id}: Successfully parsed URL: {url}")
    else:
        logger.error(f"Task {task_id}: Failed to parse URL: {url}, error: {result.get('error', 'Unknown error')}")

    return result


@celery_app.task(bind=True, name="health_check_task")
def health_check_task(self):
    """Health check task for Celery worker"""
    # Проверяем подключение к БД
    try:
        with Session(engine) as session:
            session.exec(select(ParsedPage).limit(1)).first()
        db_status = "ok"
    except Exception as e:
        db_status = f"error: {str(e)}"

    return {
        "status": "healthy",
        "worker": "celery_worker",
        "database": db_status,
        "timestamp": time.time(),
        "task_id": self.request.id
    }


@celery_app.task(bind=True, name="batch_parse_task")
def batch_parse_task(self, urls: list):
    """Celery task for parsing multiple URLs in batch"""
    task_id = self.request.id
    results = []

    logger.info(f"Task {task_id}: Starting batch parse of {len(urls)} URLs")

    for i, url in enumerate(urls):
        self.update_state(
            state="PROGRESS",
            meta={
                "current": i + 1,
                "total": len(urls),
                "status": f"Parsing URL {i + 1} of {len(urls)}"
            }
        )

        result = parse_and_save(url)
        result["url"] = url
        results.append(result)

    logger.info(f"Task {task_id}: Completed batch parse of {len(urls)} URLs")

    return {
        "task_id": task_id,
        "total_urls": len(urls),
        "successful": sum(1 for r in results if r["status"] == "success"),
        "failed": sum(1 for r in results if r["status"] == "error"),
        "results": results,
        "completed_at": time.time()
    }
```

### 3.3 Асинхронные эндпоинты в FastAPI
#### 3.3.1 Асинхронный парсинг одного URL (/parse/async)
```python
@app.post("/parse/async", response_model=TaskResponse)
async def parse_url_async(parse_request: AsyncParseRequest, current_user: User = Depends(get_current_active_user)):
    task = parse_url_task.delay(parse_request.url)
    return TaskResponse(
        task_id=task.id,
        status="pending",
        message="Задача на парсинг URL поставлена в очередь",
        url=parse_request.url,
        check_status_url=f"http://localhost:5555/task/{task.id}"
    )
```

#### 3.3.2 Пакетный асинхронный парсинг (/parse/batch)
```python
@app.post("/parse/batch", response_model=TaskResponse)
async def parse_batch_urls(batch_request: BatchParseRequest, current_user: User = Depends(get_current_active_user)):
    task = batch_parse_task.delay(batch_request.urls)
    return TaskResponse(
        task_id=task.id,
        status="pending",
        message=f"Задача на пакетный парсинг {len(batch_request.urls)} URL поставлена в очередь",
        urls=batch_request.urls,
        check_status_url=f"/tasks/{task.id}/status"
    )
```

#### 3.3.3 Получение статуса задачи (/tasks/{task_id}/status)
@app.get("/tasks/{task_id}/status")
async def get_task_status(task_id: str, current_user: User = Depends(get_current_active_user)):
    task_result = celery_app.AsyncResult(task_id)
    response = {
        "task_id": task_id,
        "status": task_result.status,
        "ready": task_result.ready(),
        "successful": task_result.successful(),
        "failed": task_result.failed()
    }
    if task_result.ready() and task_result.successful():
        response["result"] = task_result.result
    return response

## Итоговая архитектура

```text
Клиент
   │
   ▼
┌─────────────────────────────────────────────────────────────┐
│                     Docker Network                          │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐   │
│  │ fastapi-app  │───▶│ parser-app   │    │   postgres   │   │
│  │   :8000      │    │   :8001      │◀───│   :5432      │   │
│  └──────┬───────┘    └──────────────┘    └──────────────┘   │
│         │                                                   │
│         │ (ставит задачи)                                   │
│         ▼                                                   │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐   │
│  │    redis     │◀───│celery-worker │    │ celery-beat  │   │
│  │   :6379      │    │  (воркер)    │    │ (планировщик)│   │
│  └──────────────┘    └──────────────┘    └──────────────┘   │
│         │                                                   │
│         ▼                                                   │
│  ┌──────────────┐                                           │
│  │    flower    │ ◀── мониторинг задач                      │
│  │   :5555      │                                           │
│  └──────────────┘                                           │
└─────────────────────────────────────────────────────────────┘
```

## Вывод 

Docker позволяет упаковать все компоненты приложения (FastAPI, парсер, PostgreSQL, Redis, Celery) в изолированные контейнеры, обеспечивая воспроизводимость среды.

Docker Compose упрощает оркестрацию 7 сервисов, управление зависимостями и сетевыми взаимодействиями.

Синхронный вызов парсера (POST /parse) подходит для быстрых операций, но блокирует клиента.

Асинхронный вызов через Celery (POST /parse/async) позволяет:

- Мгновенно возвращать ответ клиенту

- Обрабатывать тяжёлые задачи в фоне

- Масштабировать воркеров горизонтально

- Отслеживать прогресс через Flower

Flower (доступен на порту 5555) предоставляет удобный веб-интерфейс для мониторинга задач, очередей и воркеров.