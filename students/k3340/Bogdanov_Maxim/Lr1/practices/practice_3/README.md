# Практика 1.3

В финальной версии ЛР1 Alembic настроен в основной папке проекта:

- `alembic.ini`
- `alembic/env.py`
- `alembic/versions/20260920_01_initial_schema.py`

URL базы данных берется из переменной окружения `DATABASE_URL`. Пример значения лежит в `.env.example`, а настоящий `.env` исключен из Git через `.gitignore`.

Команды для проверки:

```bash
cp .env.example .env
alembic upgrade head
```
