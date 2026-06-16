FROM python:3.11-slim

WORKDIR /app

COPY lab1/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt requests

COPY lab1/app ./app
COPY lab1/migrations ./migrations
COPY lab1/alembic.ini ./alembic.ini
COPY lab3/web/gateway.py ./gateway.py

EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && uvicorn gateway:app --host 0.0.0.0 --port 8000"]
