# База данных

## Модели и таблицы

| Модель | Таблица | Поля |
|--------|---------|------|
| `User` | `user` | `id`, `username`, `email`, `hashed_password`, `is_active`, `created_at` |
| `Category` | `category` | `id`, `title`, `user_id` |
| `Transaction` | `transaction` | `id`, `title`, `amount`, `transaction_type`, `category_id`, `user_id` |
| `Tag` | `tag` | `id`, `name` |
| `TransactionTagLink` | `transactiontaglink` | `transaction_id`, `tag_id`, `importance_level` |

`transaction_type` — перечисление `TransactionType` со значениями `income` и
`expense`.

## Связи

### one-to-many

- `User → Category` — у пользователя много категорий;
- `User → Transaction` — у пользователя много операций;
- `Category → Transaction` — в категории много операций.

Реализуется внешними ключами (`user_id`, `category_id`) и `Relationship` SQLModel.

### many-to-many

- `Transaction ↔ Tag` — операция может иметь несколько тегов и наоборот.

Реализуется через ассоциативную сущность `TransactionTagLink`, которая, согласно
требованию, содержит **дополнительное поле** `importance_level` (важность тега для
операции) помимо двух внешних ключей.

## PostgreSQL

Данные хранятся в PostgreSQL (`finance_db`). Подключение задаётся переменной
окружения `DB_URL` и читается через `os.getenv` в `database/connection.py`:

```
DB_URL=postgresql://postgres:password@localhost/finance_db
```

`engine` создаётся через `create_engine`, сессии выдаются зависимостью
`get_session`, используемой в роутерах через `Depends`.

## Alembic

Миграции схемы выполняются Alembic. `target_metadata = SQLModel.metadata`, URL
берётся из переменной окружения.

```bash
alembic revision --autogenerate -m "initial schema"
alembic upgrade head
```

Созданные миграции: начальная схема (5 таблиц) и расширение модели `User`
(добавление `hashed_password`, `is_active`, `created_at`, уникальные индексы на
`username` и `email`).
