# Модели и база данных

## Схема

| Таблица | Назначение |
| --- | --- |
| `users` | Пользователи приложения |
| `accounts` | Денежные счета пользователя |
| `categories` | Категории доходов и расходов |
| `labels` | Метки для дополнительной классификации транзакций |
| `transactions` | Финансовые операции |
| `transaction_labels` | Ассоциативная таблица many-to-many между транзакциями и метками |
| `budgets` | Бюджеты по категориям на период |
| `savings_goals` | Накопительные цели |

Всего получилось восемь таблиц. Это больше минимального требования, но для выбранной темы такая схема выглядит естественно: без бюджетов или целей приложение было бы скорее журналом операций, а не сервисом учета финансов.

Суммы в таблицах хранятся не дробными рублями, а целыми копейками:

- `accounts.opening_balance_kopecks`;
- `transactions.amount_kopecks`;
- `budgets.limit_amount_kopecks`;
- `savings_goals.target_amount_kopecks`;
- `savings_goals.current_amount_kopecks`.

Для этих колонок выбран `BigInteger`. Обычного `integer` для денег в копейках мало: он быстро ограничивает максимальную сумму, если пользователь начнет хранить крупные цели или остатки.

## Связи

### One-to-many

- `users -> accounts`
- `users -> categories`
- `users -> transactions`
- `users -> budgets`
- `users -> savings_goals`
- `accounts -> transactions`
- `categories -> transactions`
- `categories -> budgets`

### Many-to-many

Связь `transactions <-> labels` реализована через таблицу `transaction_labels`.

Это не просто таблица из двух внешних ключей. В ней есть дополнительные поля:

- `assigned_at` — время назначения метки;
- `confidence` — уверенность в назначении метки;
- `note` — пояснение к связи.

Так выполняется требование лабораторной: ассоциативная сущность должна хранить информацию о самой связи, а не только соединять две таблицы.

## Подключение к БД

Настройка подключения находится в `app/core/config.py`, движок и сессии создаются в `app/db/session.py`.

URL базы данных берется из переменной окружения:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/finance_tracker
```

Файл `.env` не коммитится. Вместо него в репозитории оставлен `.env.example`.

Код подключения к базе данных:

```python
from collections.abc import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.config import settings


def _connect_args() -> dict[str, bool]:
    if settings.database_url.startswith("sqlite"):
        return {"check_same_thread": False}
    return {}


engine_kwargs = {"connect_args": _connect_args(), "pool_pre_ping": True}
if settings.database_url.startswith("sqlite") and ":memory:" in settings.database_url:
    engine_kwargs["poolclass"] = StaticPool

engine = create_engine(settings.database_url, **engine_kwargs)


@event.listens_for(engine, "connect")
def enable_sqlite_foreign_keys(dbapi_connection, connection_record) -> None:
    if settings.database_url.startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()


SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

## Миграции

Alembic настроен в файлах:

- `alembic.ini`
- `alembic/env.py`
- `alembic/script.py.mako`
- `alembic/versions/20260920_01_initial_schema.py`

Применение миграций:

```bash
alembic upgrade head
```

Миграция создает все основные таблицы, индексы, внешние ключи и уникальные ограничения. Для локальной проверки можно сгенерировать SQL без подключения к живой базе:

```bash
alembic upgrade head --sql
```
