## Задание 1: Упаковка FastAPI приложения, базы данных и парсера данных в Docker

Для выполнения задания были созданы Docker-файлы для основного приложения и парсера:

```text
FROM python:3.12-slim

WORKDIR /app

COPY . .

RUN pip install -r requirements.txt

CMD ["python", "main.py"]
```

Также был написан docker-compose.yml
```
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: django_admin
      POSTGRES_PASSWORD: password
      POSTGRES_DB: lr_1_web2
    ports:
      - "5432:5432"
    restart: unless-stopped
    volumes:
      - pgdata:/var/lib/postgresql/data
    networks:
      - app-network

  main:
    build: ./main_app
    depends_on:
      - db
    ports:
      - "8000:8000"
    env_file:
      - ./main_app/.env
    restart: unless-stopped
    networks:
      - app-network

  parser:
    build: ./parser
    depends_on:
      - db
    ports:
      - "8052:8000"
    env_file:
      - ./parser/.env
    restart: unless-stopped
    networks:
      - app-network

volumes:
  pgdata:

networks:
  app-network:
    driver: bridge
```

## Задача 2: Вызов парсера из FastAPI

Был реализован эндпоинт для вызова парсера:
```python
@app.post("/parse")
async def parse(request: list[str] | str):
    try:
        if type(request) == str:
            temp = request
            request = [temp]

        await parse_and_save(request)

        return {"status": "Parsing completed"}
    except Exception as e:
        logger.error('Возникла ошибка: %s', e, exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
```

## Задача 3: Вызов парсера из FastAPI через очередь

Были установлены celery и redis, создан файл конфигурации для celery:
```python
import os
from celery import Celery
from dotenv import load_dotenv

load_dotenv()

broker_url = os.getenv("CELERY_BROKER_URL", "redis://redis:6379/0")
result_backend = os.getenv("CELERY_RESULT_BACKEND", broker_url)

celery_app = Celery(
    "users_parser",
    broker=broker_url,
    backend=result_backend,
    include=["tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    worker_prefetch_multiplier=1,
)
```

После этого был обновлен docker-compose файл:
```
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_USER: django_admin
      POSTGRES_PASSWORD: password
      POSTGRES_DB: lr_1_web2
    ports:
      - "5432:5432"
    restart: unless-stopped
    volumes:
      - pgdata:/var/lib/postgresql/data
    networks:
      - app-network

  redis:
    image: redis:7-alpine
    container_name: lr3-redis
    restart: unless-stopped
    ports:
      - "6379:6379"
    networks:
      - app-network

  main:
    build: ./main_app
    depends_on:
      - db
    ports:
      - "8000:8000"
    env_file:
      - ./main_app/.env
    restart: unless-stopped
    networks:
      - app-network

  parser:
    build: ./parser
    depends_on:
      - db
      - redis
    ports:
      - "8052:8000"
    env_file:
      - ./parser/.env
    restart: unless-stopped
    networks:
      - app-network

  celery:
    build:
      context: ./parser
    restart: unless-stopped
    command: celery -A tasks worker --loglevel=info
    env_file:
      - ./parser/.env
    depends_on:
      - db
      - parser
      - redis
    networks:
      - app-network

volumes:
  pgdata:

networks:
  app-network:
    driver: bridge
```

