# Лабораторная работа №1 — Сервис управления личными финансами

FastAPI + PostgreSQL + SQLModel + Alembic.

Сервис позволяет:
- создавать категории доходов и расходов;
- добавлять финансовые операции;
- помечать операции тегами (с уровнем важности);
- работать с данными через CRUD API.

## Стек

- FastAPI — веб-фреймворк и автодокументация (Swagger);
- SQLModel — ORM и модели;
- PostgreSQL — база данных (драйвер `psycopg2-binary`);
- Alembic — миграции схемы;
- python-dotenv — переменные окружения.

## Структура проекта

```
Lr1/
├── api/
│   ├── transactions.py
│   ├── categories.py
│   └── tags.py
├── database/
│   └── connection.py
├── models/
│   ├── user.py
│   ├── category.py
│   ├── transaction.py
│   ├── tag.py
│   └── link.py
├── schemas/
│   └── __init__.py
├── migrations/
│   ├── versions/
│   └── env.py
├── .env
├── .env.example
├── .gitignore
├── alembic.ini
└── main.py
```

## Модель данных

- **User** — пользователь (`id`, `username`, `email`).
- **Category** — категория (`id`, `title`, `user_id`).
- **Transaction** — операция (`id`, `title`, `amount`, `transaction_type`, `category_id`, `user_id`).
- **Tag** — тег (`id`, `name`).
- **TransactionTagLink** — ассоциативная сущность (`transaction_id`, `tag_id`, `importance_level`).

Связи:
- One-to-many: `User → Category`, `User → Transaction`, `Category → Transaction`;
- Many-to-many: `Transaction ↔ Tag` через `TransactionTagLink` (с доп. полем `importance_level`).

`transaction_type` — enum `TransactionType` (`income` / `expense`).

## Установка

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install fastapi "uvicorn[standard]" sqlmodel psycopg2-binary alembic python-dotenv
```

## Настройка переменных окружения

Создать файл `.env` (пример в `.env.example`):

```
DB_URL=postgresql://postgres:password@localhost/finance_db
```

Создать базу данных:

```bash
createdb finance_db
```

## Миграции

```bash
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```

## Запуск приложения

```bash
uvicorn main:app --reload
```

- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json

## Эндпоинты

CRUD реализован для `Category`, `Tag`, `Transaction`:

| Метод  | Путь                      | Описание                       |
|--------|---------------------------|--------------------------------|
| GET    | `/categories`             | список категорий               |
| GET    | `/categories/{id}`        | категория по id                |
| POST   | `/categories`             | создать категорию              |
| PUT    | `/categories/{id}`        | обновить категорию             |
| DELETE | `/categories/{id}`        | удалить категорию              |
| GET    | `/tags`                   | список тегов                   |
| GET    | `/tags/{id}`              | тег по id                      |
| POST   | `/tags`                   | создать тег                    |
| PUT    | `/tags/{id}`              | обновить тег                   |
| DELETE | `/tags/{id}`              | удалить тег                    |
| GET    | `/transactions`           | список операций                |
| GET    | `/transactions/{id}`      | операция с категорией и тегами |
| POST   | `/transactions`           | создать операцию               |
| PUT    | `/transactions/{id}`      | обновить операцию              |
| DELETE | `/transactions/{id}`      | удалить операцию               |
| POST   | `/transactions/{id}/tags` | привязать тег с `importance_level` |
| GET    | `/transactions/{id}/tags` | теги операции с `importance_level` |
| DELETE | `/transactions/{id}/tags/{tag_id}` | отвязать тег          |

Вложенные объекты:
- `GET /transactions/{id}` — `category` (many-to-one) и `tags` (many-to-many),
  через `response_model=TransactionReadDetailed`;
- `GET /categories/{id}` — список `transactions` категории (one-to-many),
  через `response_model=CategoryReadDetailed`;
- `GET /transactions/{id}/tags` — теги с полем ассоциативной сущности
  `importance_level` (`TransactionTagLink`).
