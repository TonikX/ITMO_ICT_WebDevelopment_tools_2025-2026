# Отчет по практикам и лабораторной работе 1

Студент: **Корольков Артем**  
Дисциплина: **Средства Web-программирования**  
Тема ЛР1: **Серверное приложение FastAPI (тайм-менеджер)**

---

## Ссылки на репозиторий и выполненные работы

- Форк репозитория: [ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026](https://github.com/ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026)
- Ветка выполнения: [`main`](https://github.com/ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026/tree/main)
- Практика 1: [папка `Pr1`](https://github.com/ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026/tree/main/Pr1), [коммиты `Pr1`](https://github.com/ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026/commits/main/?path=Pr1)
- Практика 2: [папка `Pr2`](https://github.com/ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026/tree/main/Pr2), [коммиты `Pr2`](https://github.com/ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026/commits/main/?path=Pr2)
- Практика 3: [папка `Pr3`](https://github.com/ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026/tree/main/Pr3), [коммиты `Pr3`](https://github.com/ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026/commits/main/?path=Pr3)
- Лабораторная работа 1: [папка `Lr1`](https://github.com/ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026/tree/main/Lr1), [коммиты `Lr1`](https://github.com/ArtemKorolkov/ITMO_ICT_WebDevelopment_tools_2025-2026/commits/main/?path=Lr1)
- Лабораторная работа 2: `students/K3340/Korolkov_Artem/Lr2`
- Лабораторная работа 3: `students/K3340/Korolkov_Artem/Lr3`

---

## Что реализовано по практикам 1.1-1.3

### Практика 1.1 (базовый FastAPI и типизация)
- Созданы API-роуты.
- Добавлены модели данных и аннотация типов.
- Реализована структура проекта с выносом моделей в отдельные файлы.

### Практика 1.2 (SQLModel + PostgreSQL + ORM)
- Реализованы таблицы SQLModel.
- Выполнены связи one-to-many и many-to-many.
- Реализованы CRUD-методы с работой через `Session` и зависимости FastAPI.
- Добавлены вложенные ответы для связанных сущностей.

### Практика 1.3 (Alembic + ENV + gitignore)
- Добавлены `alembic.ini` и `migrations/*`.
- Настроено чтение `DB_URL` из `.env` в миграциях.
- Добавлены `.env.example` и `.gitignore` с исключением env-файлов.

---

## Лабораторная 1 (максимальный вариант, 15 баллов)

### Используемый стек
- FastAPI
- SQLModel (SQLAlchemy under the hood)
- PostgreSQL
- Alembic
- JWT (PyJWT)
- Хэширование паролей (`hashlib`)

### Модели (финальная версия)

Файл: `Lr1/app/models.py`

- `User`
- `Project`
- `Task`
- `Tag`
- `TaskTagLink` (ассоциативная сущность)
- `TimeEntry`
- `DailyPlan`

Также используются перечисления:
- `TaskPriority`
- `TaskStatus`

#### Выполнение критериев по структуре БД
- Таблиц: **7** (требование: 5+).
- `one-to-many`: `User -> Project`, `Project -> Task`, `Task -> TimeEntry`.
- `many-to-many`: `Task <-> Tag` через `TaskTagLink`.
- Ассоциативная сущность содержит поле связи `relevance_score` (кроме FK).

---

## Код подключения к БД (финальная версия)

Файл: `Lr1/app/db.py`

```python
from sqlmodel import SQLModel, Session, create_engine
from app.core.config import DB_URL

engine = create_engine(DB_URL, echo=True)

def init_db() -> None:
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
```

---

## Реализованные эндпоинты (финальная версия)

### Системный
- `GET /` — проверка работоспособности API.

### Auth
- `POST /auth/login` — авторизация, получение JWT.

### Users
- `POST /users/register` — регистрация пользователя.
- `GET /users/me` — данные текущего пользователя.
- `GET /users/` — список пользователей.
- `PATCH /users/change-password` — смена пароля.

### Projects
- `POST /projects/` — создать проект.
- `GET /projects/` — список проектов текущего пользователя.
- `GET /projects/{project_id}/with-tasks` — проект с вложенными задачами.
- `DELETE /projects/{project_id}` — удалить проект.

### Tasks
- `POST /tasks/` — создать задачу.
- `GET /tasks/{task_id}` — получить задачу.
- `GET /tasks/{task_id}/full` — получить задачу со связанными записями времени.
- `PATCH /tasks/{task_id}` — обновить задачу.
- `DELETE /tasks/{task_id}` — удалить задачу.
- `POST /tasks/{task_id}/tags/{tag_id}` — привязать тег к задаче (с `relevance_score`).

### Tags
- `POST /tags/` — создать тег.
- `GET /tags/` — список тегов.

### Time Entries
- `POST /tasks/{task_id}/time-entries/` — добавить запись времени по задаче.

---

## Реализация требований на 15 баллов

- Регистрация и авторизация пользователей.
- Генерация JWT токена.
- Аутентификация по JWT (через dependency `get_current_user`).
- Хэширование паролей.
- API для:
  - информации о текущем пользователе,
  - списка пользователей,
  - смены пароля.

---

## Миграции и окружение

- Конфигурация Alembic: `Lr1/alembic.ini`, `Lr1/migrations/*`.
- Начальная миграция: `Lr1/migrations/versions/0001_initial.py`.
- Работа с ENV:
  - шаблон: `Lr1/.env.example`,
  - исключение env: `Lr1/.gitignore`,
  - чтение `DB_URL` в приложении и в Alembic `env.py`.

---

## Вывод

Лабораторная работа выполнена в соответствии с требованиями практик 1.1-1.3 и задания ЛР1 на максимальный балл: реализовано серверное приложение FastAPI с PostgreSQL, ORM, CRUD, связями, миграциями, JWT-аутентификацией, хэшированием и разделенной структурой проекта.

---

# Отчет по лабораторной работе 2

## Лабораторная 2 (потоки, процессы, асинхронность)

### Расположение проекта

- Новая папка: `students/K3340/Korolkov_Artem/Lr2`
- Подзадачи:
  - `task1_sum` — сравнение `threading`, `multiprocessing`, `asyncio` на вычислении суммы
  - `task2_parsing` — параллельный парсинг сайтов и запись в БД ЛР1

### Задание 1. Сумма от 1 до 10_000_000_000_000

Реализованы три программы:

- `Lr2/task1_sum/threading_sum.py`
- `Lr2/task1_sum/multiprocessing_sum.py`
- `Lr2/task1_sum/async_sum.py`

Общее для всех вариантов:

- Диапазон делится на 8 равных подзадач.
- Используется функция `calculate_sum(start, end)`.
- Сумма диапазона считается по формуле арифметической прогрессии.
- Фиксируется время выполнения (`time.perf_counter()`).

Пример запуска:

```bash
cd students/K3340/Korolkov_Artem/Lr2/task1_sum
python threading_sum.py
python multiprocessing_sum.py
python async_sum.py
```

Таблица сравнения времени (замер на локальном запуске):

| Подход | Время, сек |
|---|-----------:|
| threading |   0.002580 |
| multiprocessing |   0.156592 |
| asyncio |   0.000170 |

Комментарий:

- Для чисто CPU-задачи `multiprocessing` обычно предпочтительнее `threading` из-за GIL.
- `asyncio` удобен в первую очередь для I/O операций, а не для тяжелых вычислений CPU.

### Задание 2. Параллельный парсинг страниц с сохранением в БД

Реализованы три программы:

- `Lr2/task2_parsing/threading_parser.py`
- `Lr2/task2_parsing/multiprocessing_parser.py`
- `Lr2/task2_parsing/async_parser.py`

Что делает каждая программа:

- Берет список URL.
- Загружает HTML.
- Парсит `<title>`.
- Сохраняет результат в таблицу `tag` из БД лабораторной 1.
- Выводит на экран обработанный URL и заголовок.
- Фиксирует общее время выполнения.

Пример запуска:

```bash
cd students/K3340/Korolkov_Artem/Lr2/task2_parsing
python threading_parser.py
python multiprocessing_parser.py
python async_parser.py
```

Таблица сравнения времени (заполните фактическими замерами):

| Подход |     Время, сек |
|---|---------------:|
| threading |            1.598 |
| multiprocessing |           2.031 |
| asyncio |          1.273 |

Комментарий:

- Для сетевого I/O обычно выигрывают `threading` и `asyncio`.
- `multiprocessing` может быть избыточным для I/O задач из-за накладных расходов на процессы.
- `asyncio` часто дает лучший баланс скорости и контролируемости при большом числе запросов.

### Итог по ЛР2

В ЛР2 реализованы все требуемые подходы (`threading`, `multiprocessing`, `asyncio`) для двух типов задач:

- CPU-bound: вычисление суммы большого диапазона.
- I/O-bound: массовый парсинг веб-страниц и запись результатов в БД.

Это показывает практические различия между потоками, процессами и асинхронной моделью в Python.

---

# Отчет по лабораторной работе 3

## Лабораторная 3 (Docker, интеграция парсера, Celery + Redis)

### Расположение проекта

- Папка: `students/K3340/Korolkov_Artem/Lr3`
- Подпроекты:
  - `api/` — FastAPI-приложение из ЛР1 + маршруты парсинга + Celery
  - `parser/` — отдельный HTTP-сервис парсера
  - `docker-compose.yml` — оркестрация всех контейнеров

### Задание 1. Docker: FastAPI, PostgreSQL, парсер

**Требование:** упаковать приложение ЛР1, БД и парсер ЛР2 в контейнеры, вызвать парсер по HTTP, описать Dockerfile и `docker-compose.yml`.

**Реализация:**

- `parser/main.py` — FastAPI с `POST /parse?url=...` (загрузка страницы, извлечение `<title>`, запись в таблицу `tag`).
- `parser/core.py` — логика парсинга и сохранения в PostgreSQL (адаптация ЛР2).
- `parser/Dockerfile` — образ на `python:3.12-slim`, установка зависимостей, запуск `uvicorn` на порту `8001`.
- `api/Dockerfile` — образ API с миграциями Alembic при старте (`entrypoint.sh`).
- `docker-compose.yml` — сервисы `db`, `parser`, `api`, `redis`, `celery_worker`.

Запуск:

```bash
cd students/K3340/Korolkov_Artem/Lr3
docker compose up --build
```

Проверка парсера напрямую:

```bash
curl -X POST "http://localhost:8001/parse?url=https://example.com"
```

### Задание 2. Вызов парсера из FastAPI (синхронно)

**Требование:** эндпоинт в основном API принимает URL, вызывает парсер в отдельном контейнере и возвращает результат.

**Реализация:**

- Файл `api/app/routers/parse.py`, маршрут `POST /parse/sync`.
- Переменная окружения `PARSER_URL` (в Docker: `http://parser:8001`).
- HTTP-клиент `httpx` отправляет запрос в `POST {PARSER_URL}/parse`.

Проверка:

```bash
curl -X POST "http://localhost:8000/parse/sync?url=https://example.com"
```

### Задание 3. Вызов парсера через очередь (Celery + Redis)

**Требование:** добавить Celery и Redis, фоновую задачу парсинга, сервисы в Compose, эндпоинт постановки задачи в очередь.

**Реализация:**

- Зависимости: `celery[redis]`, `redis` в `api/requirements.txt`.
- `api/app/celery_app.py` — конфигурация Celery (брокер и backend — Redis).
- `api/app/tasks.py` — задача `parse_url_task`, вызывает парсер по HTTP.
- `api/app/routers/parse.py`:
  - `POST /parse/async` — ставит задачу в очередь, возвращает `task_id`;
  - `GET /parse/async/{task_id}` — статус и результат.
- В `docker-compose.yml`: сервисы `redis` и `celery_worker`.

Проверка:

```bash
curl -X POST "http://localhost:8000/parse/async?url=https://www.python.org"
# ответ: {"task_id": "...", "status": "PENDING", ...}

curl "http://localhost:8000/parse/async/<task_id>"
# после выполнения: status SUCCESS и result с данными парсинга
```

Проверка Redis:

```bash
docker compose exec redis redis-cli ping
docker compose exec redis redis-cli keys "*"
```

### Ключевые файлы

| Файл | Назначение |
|------|------------|
| `docker-compose.yml` | Оркестрация контейнеров и переменные окружения |
| `api/Dockerfile` | Сборка образа основного API |
| `api/entrypoint.sh` | Миграции Alembic + запуск Uvicorn |
| `api/app/routers/parse.py` | Эндпоинты синхронного и асинхронного парсинга |
| `api/app/celery_app.py` | Настройка Celery |
| `api/app/tasks.py` | Фоновая задача парсинга |
| `parser/main.py` | HTTP API парсера |
| `parser/core.py` | Парсинг HTML и INSERT в `tag` |

### Итог по ЛР3

Реализована микросервисная схема: основное приложение, отдельный парсер и PostgreSQL в Docker, синхронная интеграция по HTTP и асинхронная обработка через Celery с Redis как брокером сообщений.
