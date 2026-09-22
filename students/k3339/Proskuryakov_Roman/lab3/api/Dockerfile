FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /srv

COPY lab1/requirements.txt ./requirements-app.txt
COPY lab3/api/requirements.txt ./requirements-service.txt
RUN pip install --no-cache-dir -r requirements-app.txt -r requirements-service.txt

# Приложение и миграции из ЛР1
COPY lab1/alembic.ini .
COPY lab1/migrations ./migrations
COPY lab1/app ./app

# Надстройка ЛР3: роутер парсера и очередь задач.
COPY lab3/api/service ./service

RUN useradd --create-home --uid 1000 api
USER api

EXPOSE 8000

CMD ["uvicorn", "service.main:app", "--host", "0.0.0.0", "--port", "8000"]
