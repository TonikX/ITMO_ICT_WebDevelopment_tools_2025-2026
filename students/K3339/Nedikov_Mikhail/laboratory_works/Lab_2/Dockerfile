FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN pip install --no-cache-dir celery[redis] aiohttp beautifulsoup4

COPY . .

ENV PYTHONPATH=/app

EXPOSE 8001

CMD ["python", "parser_api.py"]