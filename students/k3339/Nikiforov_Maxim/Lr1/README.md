# Лабораторная работа 1 — Personal Finance API

## Возможности

- ручная регистрация, вход, JWT-аутентификация и смена пароля;
- CRUD счетов, категорий, операций, бюджетов, целей и тегов;
- нейтральные категории: направление `income/expense` выбирается у операции;
- запрет операций, которые уводят остаток счёта ниже нуля;
- вложенная выдача операций со счётом, категорией и метаданными тегов;
- отчёт доходов/расходов и контроль превышения бюджета;
- 9 таблиц, one-to-many и many-to-many через ассоциативную сущность;
- PostgreSQL, SQLAlchemy 2, Alembic и Docker Compose.

## Запуск

```bash
cp .env.example .env
# Записать в JWT_SECRET результат команды: openssl rand -hex 48
docker compose up --build
```

После старта доступны:

- Swagger UI: <http://localhost:8000/docs>
- OpenAPI JSON: <http://localhost:8000/openapi.json>
- health-check: <http://localhost:8000/health>

Для запуска без Docker нужен PostgreSQL:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export DATABASE_URL=postgresql+psycopg://finance:finance@localhost:5433/finance
export JWT_SECRET="$(openssl rand -hex 48)"
alembic upgrade head
uvicorn app.main:app --reload
```

## Первый сценарий

1. `POST /api/v1/auth/register` с `email`, `username`, `password`.
2. `POST /api/v1/auth/login`, скопировать `access_token`.
3. В Swagger нажать **Authorize** и передать `Bearer <token>` либо добавить HTTP-заголовок вручную.
4. Создать счёт, категории/теги, затем операции и бюджет. Сумма операции всегда положительная, а её направление задаётся полем `kind`: `income` прибавляет сумму, `expense` вычитает.
5. Получить отчёт `/api/v1/reports/summary?date_from=2026-01-01&date_to=2026-12-31`.

Архитектурная карта: [ARCHITECTURE.md](ARCHITECTURE.md).
