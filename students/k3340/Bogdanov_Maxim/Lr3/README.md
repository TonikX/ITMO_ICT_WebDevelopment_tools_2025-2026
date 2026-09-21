# Лабораторная работа 3

Docker, parser-service и очередь Celery для Personal Finance API.

## Запуск

```bash
cd students/k3340/Bogdanov_Maxim/Lr3
docker compose up --build
```

Сервисы:

- `api`: FastAPI из ЛР1, порт `8000`;
- `parser`: HTTP-сервис парсера из ЛР2, порт `8001`;
- `postgres`: PostgreSQL, порт хоста `5433`;
- `redis`: брокер Celery, порт хоста `6380`;
- `migrator`: запуск Alembic-миграций перед стартом API и parser-service;
- `celery-worker`: фоновый обработчик задач парсинга.

## Проверка

```bash
curl http://localhost:8000/health
curl http://localhost:8001/health
```

Swagger UI:

```text
http://localhost:8000/docs
```

Для демонстрации в Postman можно импортировать коллекцию:

```text
Lr3/postman/Lab3_Docker_Parser.postman_collection.json
```

Перед запросами к основному API нужен JWT-токен:

```bash
TOKEN=$(curl -sS -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"lab3.$(date +%s)@example.com\",\"full_name\":\"Maxim Bogdanov\",\"password\":\"strong-password\"}" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])')
```

Синхронный вызов парсера через основное API:

```bash
curl -X POST http://localhost:8000/parser/parse \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://data.worldbank.org/"}'
```

Вызов через очередь:

```bash
curl -X POST http://localhost:8000/parser/tasks \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"url":"https://www.bankofengland.co.uk/statistics"}'
```

В ответе будет `task_id`. Статус можно проверить так:

```bash
curl http://localhost:8000/parser/tasks/<task_id> \
  -H "Authorization: Bearer $TOKEN"
```
