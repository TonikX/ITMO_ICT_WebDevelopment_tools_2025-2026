# Лабораторная работа 3

Лабораторная добавляет к FastAPI-приложению Time Manager фоновый парсинг URL с помощью Celery и Redis.

## Как работает

```text
Клиент → FastAPI → Redis → Celery worker → PostgreSQL
```

1. Авторизованный пользователь отправляет URL.
2. FastAPI ставит задачу в очередь Celery и сразу возвращает `202 Accepted` с `task_id`.
3. Celery worker загружает страницу и извлекает `<title>`.
4. Заголовок сохраняется в PostgreSQL как новая задача текущего пользователя.

## Структура

```text
lr3/
├── background/
│   ├── celery_app.py  # конфигурация Celery
│   ├── parser.py      # загрузка страницы и извлечение title
│   ├── tasks.py       # фоновая задача
│   ├── schemas.py     # схемы запроса и ответа
│   ├── router.py      # FastAPI-эндпоинт
│   └── main.py        # подключение роутера к lab01
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## Запуск

Из папки `lr3`:

```powershell
docker compose up --build -d
docker compose ps
```

Сервисы:

| Сервис | Адрес |
|---|---|
| FastAPI | `http://localhost:8002` |
| Swagger | `http://localhost:8002/docs` |
| PostgreSQL | `localhost:5434` |
| Redis | `localhost:6380` |

## Проверка

### 1. Зарегистрировать пользователя

`POST /api/auth/register`

```json
{
  "email": "user@example.com",
  "username": "user",
  "password": "secret123",
  "full_name": "Test User"
}
```

### 2. Получить JWT

`POST /api/auth/login` принимает OAuth2 form с `username` и `password`. Скопируйте `access_token` и авторизуйтесь через кнопку **Authorize** в Swagger.

### 3. Поставить парсинг в очередь

`POST /api/parser/`

```json
{
  "url": "https://example.com/"
}
```

Ожидаемый ответ:

```json
{
  "task_id": "идентификатор-задачи-celery",
  "status": "queued"
}
```

HTTP-статус ответа — `202 Accepted`.

### 4. Проверить выполнение

Логи worker:

```powershell
docker compose logs worker
```

После выполнения вызвать `GET /api/tasks/`. В списке появится задача с заголовком страницы `Example Domain`.

Проверка Redis и Celery worker:

```powershell
docker compose exec redis redis-cli ping
docker compose exec worker celery -A background.celery_app:celery_app inspect ping
```

## Остановка

```powershell
docker compose down
```
