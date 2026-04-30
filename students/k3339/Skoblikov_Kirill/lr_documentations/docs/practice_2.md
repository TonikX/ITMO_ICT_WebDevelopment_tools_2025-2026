# Практика 2: Настройка БД, SQLModel и миграции через Alembic

## Цель:
Заменить временную бд на PostgreSQL с помощью SQLModel, настроить миграцции с помощью Alembic

## Подключение к БД:
**connection.py**
```python
from sqlmodel import SQLModel, Session, create_engine

db_url = 'postgresql://postgres:123@localhost/db_name'
engine = create_engine(db_url, echo=True)


def init_db():
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
```
**main.py**
```python
@app.on_event("startup")
def on_startup():
    init_db()
```

## Эндпоинты

| Метод  | Назначение                              | URL                                |
|--------|-----------------------------------------|------------------------------------|
| GET    | Получение списка пользователей          | `/users`                           |
| GET    | Получение пользователя по id            | `/users/{user_id}`                 |
| GET    | Получение бюджетов пользователя         | `/user_budgets/{user_id}`          |
| GET    | Получение счетов пользователя           | `/user_accounts/{user_id}`         |
| POST   | Добавление нового пользователя          | `/users`                           |
| PATCH  | Изменение данных о пользователе         | `/users/{user_id}`                 |
| DELETE | Удаление пользователя                   | `/users/{user_id}`                 |
| GET    | Получение списка категорий              | `/categories`                      |
| GET    | Получение категории по id               | `/categories/{category_id}`        |
| POST   | Добавление новой категории              | `/categories`                      |
| PATCH  | Изменение категории                     | `/categories/{category_id}`        |
| DELETE | Удаление категории                      | `/categories/{category_id}`        |
| GET    | Получение всех бюджетов                 | `/budget_list`                     |
| GET    | Получение конкретного бюджета по его id | `/budget/{budget_id}`              |
| GET    | Получение всех транзакций в бюджете     | `/budget_transactions/{budget_id}` |
| POST   | Добавление нового бюджета               | `/budget`                          |
| PATCH  | Изменение данных в существующем бюджете | `/budget{budget_id}`               |
| DELETE | Удаление бюджета по id                  | `/budget/{budget_id}`              |
| GET    | Получение всех транзакций               | `/transactions`                    |
| GET    | Получение конкретной транзакции         | `/transactions/{transaction_id}`   |
| POST   | Добавление новой транзакции             | `/transactions`                    |
| PATCH  | Изменение транзакции                    | `/transactions/{transaction_id}`   |
| DELETE | Удаление транзакции                     | `/transactions/{transaction_id}`   |
| GET    | Получение всех счетов                   | `/accounts`                        |
| GET    | Получение конкретного счета             | `/accounts/{account_id}`           |
| POST   | Добавление счета                        | `/accounts`                        |
| PATCH  | Изменение счета                         | `/accounts/{account_id}`           |
| DELETE | Удаление счета                          | `/accounts/{account_id}`           |

# Итог:
Все сущности перенесены в PostgreSQL с помощью SQLModel