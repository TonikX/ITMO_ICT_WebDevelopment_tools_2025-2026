# Архитектура

## Структура проекта

```
Lr1/
├── api/
│   ├── auth.py            # регистрация, логин
│   ├── users.py           # /me, список, смена пароля
│   ├── categories.py      # CRUD категорий
│   ├── tags.py            # CRUD тегов
│   └── transactions.py    # CRUD операций + привязка тегов
├── auth/
│   ├── security.py        # хэширование паролей, создание JWT
│   └── dependencies.py    # get_current_user / get_current_active_user
├── core/
│   └── config.py          # JWT-настройки из переменных окружения
├── database/
│   └── connection.py      # engine, get_session, init_db
├── models/
│   ├── user.py
│   ├── category.py
│   ├── transaction.py
│   ├── tag.py
│   └── link.py            # ассоциативная сущность
├── schemas/
│   └── __init__.py        # Create / Read / Public-схемы
├── migrations/            # Alembic
└── main.py
```

## Описание директорий

- **api/** — роутеры FastAPI, по одному модулю на сущность и на аутентификацию;
- **auth/** — безопасность: хэширование паролей, выпуск JWT и зависимости для
  извлечения текущего пользователя из токена;
- **core/** — конфигурация (секреты и параметры JWT читаются через `os.getenv`);
- **database/** — подключение к PostgreSQL: `engine`, `get_session`, `init_db`;
- **models/** — таблицы SQLModel и их связи;
- **schemas/** — Pydantic/SQLModel-схемы запросов и ответов (без утечки хэша);
- **migrations/** — версии схемы Alembic.

## Схема взаимодействия компонентов

```
Клиент → FastAPI (api/*) → зависимость get_session → SQLModel → PostgreSQL
                       ↘ auth/dependencies (JWT) → текущий пользователь
```

1. Запрос приходит в роутер `api/*`.
2. Через `Depends(get_session)` открывается сессия БД, через
   `Depends(get_current_active_user)` — проверяется JWT (для защищённых эндпоинтов).
3. Роутер выполняет операции SQLModel и возвращает данные в формате `response_model`.
