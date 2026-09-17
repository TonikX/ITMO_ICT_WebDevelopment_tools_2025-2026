# Лабораторная работа 1 — Personal Finance API

Серверное приложение на FastAPI для учёта личных финансов: транзакции, категории,
теги, бюджеты и финансовые цели. PostgreSQL + async SQLAlchemy 2.0, миграции Alembic,
аутентификация по JWT.

Требуется Python 3.12+ (используется синтаксис дженериков) и Docker.

## Запуск

```bash
cp .env-example .env          # и поменять JWT_SECRET_KEY
docker compose up -d          # PostgreSQL на 5432

python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

alembic upgrade head          # накатить схему
uvicorn app.main:app --reload
```

Swagger: <http://127.0.0.1:8000/docs>

## Структура

```
lab1/
├── app/
│   ├── api/
│   │   ├── deps.py            зависимости: сессия, репозитории, текущий пользователь
│   │   └── routers/           auth, users, categories, tags, transactions, budgets, goals
│   ├── core/                  config, database, security, exceptions
│   ├── models/                ORM-модели, по файлу на сущность
│   ├── repositories/          слой доступа к данным
│   ├── schemas/               Pydantic Create / Update / Read
│   └── main.py                сборка приложения
├── migrations/                Alembic
├── alembic.ini
├── docker-compose.yml
└── requirements.txt
```

## Подсказки

| Команда | Что делает |
| --- | --- |
| `alembic revision --autogenerate -m "..."` | новая миграция по изменениям в моделях |
| `alembic upgrade head` / `alembic downgrade -1` | накатить / откатить |
| `alembic check` | убедиться, что модели и схема БД совпадают |
| `black app migrations && isort app migrations` | форматирование |
