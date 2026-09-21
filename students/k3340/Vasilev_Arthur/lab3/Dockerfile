FROM python:3.11-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

COPY lab01/requirements.txt /tmp/requirements-lab01.txt
COPY lr3/requirements.txt /tmp/requirements-lr3.txt
RUN pip install --no-cache-dir \
    -r /tmp/requirements-lab01.txt \
    -r /tmp/requirements-lr3.txt

COPY lab01/alembic.ini ./alembic.ini
COPY lab01/migrations ./migrations
COPY lab01/app ./app
COPY lr3/background ./background
