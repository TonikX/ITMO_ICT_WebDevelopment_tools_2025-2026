FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app
COPY parser_service ./parser_service
COPY alembic.ini .
COPY migrations ./migrations

CMD ["fastapi", "run", "app/main.py", "--port", "8000"]
