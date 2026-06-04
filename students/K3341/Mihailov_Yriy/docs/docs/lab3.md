# Отчет по лабораторной работе 3

Выполнил: Михайлов Юрий, К3341  

---

# Упаковка FastAPI приложения в Docker, работа с источниками данных и очереди

## Цель работы

Научиться упаковывать FastAPI приложение в Docker, интегрировать парсер данных с базой данных, вызывать парсер через API и через очередь сообщений.

## Выполненные задачи

### Подзадача 1: Упаковка FastAPI приложения, базы данных и парсера данных в Docker

#### Созданные файлы

**docker-compose.yml** – основной файл оркестрации, описывающий все сервисы:
- `db` – контейнер с PostgreSQL, хранит данные приложения
- `redis` – брокер сообщений для Celery
- `fastapi_app` – основное веб-приложение на FastAPI
- `parser_service` – отдельный сервис для парсинга данных
- `celery_worker` – воркер для асинхронного выполнения задач

#### Функции файлов

Файлы парсера (`parser_api.py`, `celery_app.py`) обеспечивают:
- `parser_api.py` – HTTP сервер для приема запросов на парсинг
- `celery_app.py` – определение Celery задач для асинхронного парсинга
- `parser_main.py` – основная логика парсинга веб-страниц и сохранения в БД

#### Взаимодействие сервисов в Docker

Все сервисы объединены в сеть `app_network`. База данных доступна по имени сервиса `db`, Redis – по имени `redis`. FastAPI приложение обращается к парсер-сервису по HTTP через имя `parser_service`. Celery worker подключается к Redis для получения задач.

При запуске `docker-compose up --build` последовательно поднимаются:
1. База данных PostgreSQL
2. Redis
3. FastAPI приложение (выполняются миграции Alembic, затем запуск сервера)
4. Парсер-сервис (uvicorn сервер на порту 8001)
5. Celery worker (ожидание задач из очереди)

### Подзадача 2: Вызов парсера из FastAPI

#### Добавленный эндпоинт

В FastAPI приложение добавлен эндпоинт для прямого вызова парсера:

```python
@app.post("/api/parse-direct")
async def parse_direct(request: ParseRequest):
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            "http://parser_service:8001/parse",
            json={"url": request.url, "user_id": request.user_id}
        )
        return response.json()
```

#### Схема работы

1. Клиент отправляет POST запрос на `/api/parse-direct` с URL для парсинга
2. FastAPI приложение через HTTP-клиент (httpx) отправляет запрос парсер-сервису
3. Парсер-сервис выполняет синхронный парсинг страницы
4. Результат сохраняется в базу данных
5. Ответ возвращается клиенту после завершения всей операции

Этот способ синхронный – клиент ожидает полного завершения парсинга и сохранения данных.

### Подзадача 3: Вызов парсера из FastAPI через очередь

#### Добавленные эндпоинты

**Эндпоинт для постановки задачи в очередь:**
```python
@app.post("/api/parse-queue")
async def parse_via_queue(request: ParseRequest):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "http://parser_service:8001/parse-queue",
            json={"url": request.url, "user_id": request.user_id}
        )
        return response.json()
```

**Эндпоинт для проверки статуса задачи:**
```python
@app.get("/api/task-status/{task_id}")
async def get_task_status(task_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"http://parser_service:8001/task-status/{task_id}"
        )
        return response.json()
```

#### Схема работы

1. Клиент отправляет POST запрос на `/api/parse-queue`
2. FastAPI пересылает запрос парсер-сервису
3. Парсер-сервис создает Celery задачу и отправляет её в Redis
4. Парсер-сервис немедленно возвращает `task_id`
5. Celery worker забирает задачу из Redis и выполняет парсинг
6. Клиент может проверять статус задачи через `/api/task-status/{task_id}`

Этот способ асинхронный – клиент не ждет завершения парсинга. Тяжелая операция выполняется в фоновом процессе, что не блокирует основной поток приложения.

#### Celery конфигурация

В файле `celery_app.py` определены задачи:
- `parse_url_task` – парсинг одного URL
- `parse_batch_task` – массовый парсинг списка URL

Celery использует Redis как брокер сообщений и бэкенд для хранения результатов. Конфигурация задается через переменные окружения.

## Структура проекта

```
laboratory_works/
├── Lab_1/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── app (FastAPI приложение)
│   ├── alembic.ini
│   └── migrations/
├── Lab_2/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── parser_api.py (API сервис парсера)
│   ├── celery_app.py (Celery задачи)
│   └── task_2/
│       └── parser_main.py (логика парсинга)
├── docker-compose.yml
└── .env
```

## Запуск приложения

```
docker-compose up --build
```

После запуска доступны:
- FastAPI приложение: http://localhost:8000
- Документация API: http://localhost:8000/docs
- Парсер-сервис: http://localhost:8001


## Вывод

В ходе работы было выполнено:
1. FastAPI приложение, база данных и парсер упакованы в Docker контейнеры с использованием Docker Compose
2. Реализован эндпоинт для прямого синхронного вызова парсера
3. Реализована асинхронная очередь задач на базе Celery и Redis для выполнения парсинга без блокировки основного приложения

Все сервисы работают изолированно в контейнерах, взаимодействуя через сеть Docker. Асинхронная очередь позволяет эффективно обрабатывать тяжелые задачи парсинга без снижения отзывчивости API.
