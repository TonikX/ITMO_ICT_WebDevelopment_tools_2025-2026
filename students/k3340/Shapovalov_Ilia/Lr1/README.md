# Лабораторная работа 1

Тема: серверное приложение для управления временем и задачами.

## Архитектура

Проект разложен по схеме, близкой к `distributed-dating/auth_service`, но без лишних для первой лабы брокеров и DI-контейнеров:

```text
src/time_manager/
├── domain          # enum-ы, исключения, порты
├── application     # DTO-команды и use cases
├── infra           # настройки, SQLAlchemy, репозитории, JWT, пароли
└── presentation    # FastAPI routes, schemas, dependencies, handlers
```

Зависимости направлены к бизнес-сценариям: роуты вызывают use cases, use cases работают через unit of work и порты, инфраструктура реализует хранение и security.

## Возможности

- регистрация и вход пользователя;
- JWT-аутентификация;
- получение профиля, списка пользователей и смена пароля;
- CRUD для проектов, задач, тегов и записей затраченного времени;
- связь one-to-many: пользователь -> проекты, проект -> задачи, задача -> записи времени;
- связь many-to-many: задачи <-> теги через `task_tags`;
- ассоциативная сущность `task_tags` содержит дополнительное поле `note`;
- миграции Alembic;
- документация MkDocs.

## Запуск

```bash
uv sync
cp .env.example .env
docker compose up -d
uv run alembic upgrade head
uv run uvicorn time_manager.presentation:app --reload
```

По умолчанию приложение ожидает PostgreSQL:

```text
postgresql+psycopg://postgres:postgres@localhost:5432/time_manager
```

Для локальной проверки без PostgreSQL можно указать SQLite:

```bash
DATABASE_URL=sqlite:///./time_manager.db uv run alembic upgrade head
DATABASE_URL=sqlite:///./time_manager.db uv run uvicorn time_manager.presentation:app --reload
```

Проверить миграции на PostgreSQL:

```bash
docker compose up -d
uv run alembic downgrade base
uv run alembic upgrade head
```

## Тесты

```bash
uv run pytest
```

## Документация

```bash
uv run mkdocs serve
```

## Качество кода

```bash
uv run ruff check .
uv run mypy src tests
```

Полная проверка:

```bash
uv run ruff format .
uv run ruff check .
uv run mypy src tests
uv run pytest -q
```
