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
├── auth/
│   ├── security.py        # хэширование паролей + создание JWT
│   └── dependencies.py    # get_current_user / get_current_active_user
├── core/
│   └── config.py          # JWT-настройки из переменных окружения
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

Дополнительные роутеры в `api/`: `auth.py` (регистрация, логин) и `users.py`
(текущий пользователь, список, смена пароля).

## Модель данных

- **User** — пользователь (`id`, `username`, `email`, `hashed_password`, `is_active`, `created_at`).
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
pip install fastapi "uvicorn[standard]" sqlmodel psycopg2-binary alembic python-dotenv \
    bcrypt "python-jose[cryptography]" python-multipart
```

## Настройка PostgreSQL

Создать базу данных:

```bash
createdb finance_db
```

## Настройка .env

Создать файл `.env` (пример в `.env.example`):

```
DB_URL=postgresql://postgres:password@localhost/finance_db
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Сгенерировать `SECRET_KEY`:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Все настройки читаются через `os.getenv` (`database/connection.py`, `core/config.py`);
секреты в коде не хранятся.

## Миграции Alembic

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

## Аутентификация

### Регистрация

`POST /auth/register` — тело `{"username", "email", "password"}`.
Проверяется уникальность `username` и `email`. Пароль хранится только в виде
bcrypt-хэша. Ответ — `UserPublic` (без хэша).

### Авторизация (JWT)

`POST /auth/login` — форма OAuth2 (`username`, `password`).
Возвращает `{"access_token", "token_type": "bearer"}`. JWT подписывается
`SECRET_KEY` и содержит идентификатор пользователя в поле `sub`.

Использование токена:

```bash
curl -H "Authorization: Bearer <access_token>" http://127.0.0.1:8000/users/me
```

### Получение текущего пользователя

`GET /users/me` — данные текущего пользователя (`UserPublic`).
Зависимости `get_current_user` / `get_current_active_user` извлекают пользователя
из JWT. Хэш пароля никогда не возвращается.

### Список пользователей

`GET /users` — список пользователей в безопасной схеме `UserPublic`
(без `hashed_password`). Требует авторизации.

### Смена пароля

`POST /users/change-password` — тело `{"old_password", "new_password"}`.
Требует авторизации, проверяет старый пароль, сохраняет новый хэш.

## Swagger

В Swagger UI (`/docs`) доступна кнопка **Authorize** (схема `OAuth2PasswordBearer`,
`tokenUrl = auth/login`). Порядок:

1. Зарегистрироваться через `POST /auth/register`.
2. Нажать **Authorize**, ввести `username` и `password` — Swagger сам вызовет
   `POST /auth/login` и подставит токен.
3. Защищённые эндпоинты (`/users/me`, `/users`, `/users/change-password`)
   работают с этим токеном.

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
