# Лабораторная работа 3 — Docker, источники данных и очереди

Personal Finance API из ЛР1, парсер из ЛР2 и очередь задач — всё в контейнерах.

Шесть сервисов:

| Сервис | Что делает |
| --- | --- |
| `db` | PostgreSQL 16 |
| `redis` | брокер и хранилище результатов Celery |
| `migrate` | одноразово накатывает миграции и завершается |
| `parser` | отдельное FastAPI-приложение: скачивает страницу и достаёт из неё данные |
| `api` | основное приложение; зовёт парсер по HTTP и ставит задачи в очередь |
| `worker` | Celery-воркер: берёт задачи, зовёт парсер, пишет в базу |
| `beat` | планировщик периодических задач |

## Запуск

```bash
cp .env-example .env          # поменять JWT_SECRET_KEY
docker compose up -d --build
docker compose ps             # все должны быть healthy
```

- Swagger основного API — <http://localhost:8000/docs>
- Swagger парсера — <http://localhost:8001/docs>

## Проверка

```bash
# 1. регистрация и токен
curl -s -X POST localhost:8000/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"username":"roman","email":"r@example.com","password":"supersecret"}'

TOKEN=$(curl -s -X POST localhost:8000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"roman","password":"supersecret"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')

# 2. синхронный вызов: api -> parser -> база
curl -s -X POST localhost:8000/parser/run \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"url":"https://www.cbr.ru/"}'

# 3. через очередь
TASK=$(curl -s -X POST localhost:8000/parser/tasks \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"urls":["https://en.wikipedia.org/wiki/Budget"]}' \
  | python3 -c 'import sys,json;print(json.load(sys.stdin)["task_id"])')

curl -s localhost:8000/parser/tasks/$TASK -H "Authorization: Bearer $TOKEN"

# 4. история
curl -s localhost:8000/parser/pages -H "Authorization: Bearer $TOKEN"
```

Логи воркера и планировщика:

```bash
docker compose logs -f worker beat
```

## Структура

```
lab3/
├── api/                      надстройка над приложением из ЛР1
│   ├── service/
│   │   ├── main.py           приложение ЛР1 + роутер парсера
│   │   ├── clients.py        HTTP-клиент к сервису-парсеру
│   │   ├── router.py         /parser/run, /parser/tasks, /parser/pages
│   │   ├── repositories.py   сохранение и история parsed_page
│   │   ├── schemas.py
│   │   ├── deps.py
│   │   ├── config.py         только новые настройки
│   │   └── tasks/            Celery: конфигурация, задачи, запись в БД
│   ├── requirements.txt      только то, чего не было в ЛР1
│   └── Dockerfile
├── parser/                   отдельный сервис разбора страниц
│   ├── app/
│   └── Dockerfile
├── docker-compose.yml
└── .env-example
```

Кода ЛР1 здесь нет: контекст сборки образа `api` — папка `students/k3339/Proskuryakov_Roman`,
и `lab1/app` вместе с миграциями копируется в образ прямо оттуда. Правки в первой
работе автоматически доезжают до третьей, копию поддерживать не нужно.
