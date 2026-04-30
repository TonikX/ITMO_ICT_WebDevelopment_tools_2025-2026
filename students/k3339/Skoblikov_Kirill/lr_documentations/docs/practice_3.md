# Практика 3: Миграции, ENV, GitIgnore и структура проекта

### В папке pr_3 содержится финальная версия проекта

**Структура проекта:**
```
pr_3/
├── migrations/
│   ├── versions/
│   ├── env.py
│   ├── README.md
│   └── script.py.mako
├── .env
├── .gitignore
├── alembic.ini
├── auth.py
├── connection.py
├── main.py
├── models.py
└── requirements.txt
```

Чувствительные данные находятся в .env и оттуда импортируются при надобности:
```python
db_url = os.getenv('DB_ADMIN')
```


## Модели данных:

### `User:` - хранит данные о пользователе
- `id: int` - первичный ключ
- `hash_password: str` - обязательное поле
- `full_name: str` - обязательное поле
- `age: int | None` - необязательное поле
- `email: str` - обязательное поле
- `login: str = Field(unique=True, index=True)` - обязательное уникальное поле
- `budgets: List["Budget"]`
- `accounts: List["Account"]`

### `Category` - хранит данные о категориях
- `id: int` - первичный ключ
- `title: str` - обязательное поле
- `description: str | None` - необязательное поле
- `transactions: List["Transaction"]`

### `Budget` - хранит данные о бюджетах
- `id: int` - первичный ключ
- `user_login: str` - внешний ключ
- `name: str` - обязательное поле
- `planned_amount: float` - обязательное поле
- `spent_amount: float` - обязательное поле
- `start_date: date` - обязательное поле
- `end_date: date` - обязательное поле
- `description: str | None` - необязательное поле

### `Transaction` - хранит данные о транзакциях
- `id: int` - первичный ключ
- `date: date` - обязательное поле
- `name: str` - обязательное поле
- `amount: float` - обязательное поле
- `type: Type` - обязательное поле
- `description: str | None` - необязательное поле
- `category_id: int` - внешний ключ
- `budget_id: int` - внешний ключ

### `Account` - хранит данные о счетах
- `id: int` - первичный ключ
- `user_login: str` - внешний ключ
- `name: str` - обязательное поле
- `type: AccountType` - обязательное поле
- `currency: str` - обязательное поле
- `current_balance: float` - обязательное поле


## Эндпоинты

| Метод  | Назначение                                    | URL                                |
|--------|-----------------------------------------------|------------------------------------|
| POST   | Регистрация пользователя                      | `/register`                        |
| POST   | Авторизация пользователя                      | `/login`                           |
| GET    | Получение информации об авториз. пользователе | `/users/me`                        |
| PATCH  | Смена пароля                                  | `/users/me/password`               |
| GET    | Получение списка пользователей                | `/users`                           |
| GET    | Получение пользователя по id                  | `/users/{user_id}`                 |
| GET    | Получение бюджетов пользователя               | `/user_budgets/{user_id}`          |
| GET    | Получение счетов пользователя                 | `/user_accounts/{user_id}`         |
| POST   | Добавление нового пользователя                | `/users`                           |
| PATCH  | Изменение данных о пользователе               | `/users/{user_id}`                 |
| DELETE | Удаление пользователя                         | `/users/{user_id}`                 |
| GET    | Получение списка категорий                    | `/categories`                      |
| GET    | Получение категории по id                     | `/categories/{category_id}`        |
| POST   | Добавление новой категории                    | `/categories`                      |
| PATCH  | Изменение категории                           | `/categories/{category_id}`        |
| DELETE | Удаление категории                            | `/categories/{category_id}`        |
| GET    | Получение всех бюджетов                       | `/budget_list`                     |
| GET    | Получение конкретного бюджета по его id       | `/budget/{budget_id}`              |
| GET    | Получение всех транзакций в бюджете           | `/budget_transactions/{budget_id}` |
| POST   | Добавление нового бюджета                     | `/budget`                          |
| PATCH  | Изменение данных в существующем бюджете       | `/budget{budget_id}`               |
| DELETE | Удаление бюджета по id                        | `/budget/{budget_id}`              |
| GET    | Получение всех транзакций                     | `/transactions`                    |
| GET    | Получение конкретной транзакции               | `/transactions/{transaction_id}`   |
| POST   | Добавление новой транзакции                   | `/transactions`                    |
| PATCH  | Изменение транзакции                          | `/transactions/{transaction_id}`   |
| DELETE | Удаление транзакции                           | `/transactions/{transaction_id}`   |
| GET    | Получение всех счетов                         | `/accounts`                        |
| GET    | Получение конкретного счета                   | `/accounts/{account_id}`           |
| POST   | Добавление счета                              | `/accounts`                        |
| PATCH  | Изменение счета                               | `/accounts/{account_id}`           |
| DELETE | Удаление счета                                | `/accounts/{account_id}`           |

## Итог:
В ходе работы было разработано 5 моделей данных и полный набор CRUD операций к ним с вложенными объектами, настроены
подключение к базе данных и миграции, реализована регистрация и авторизация пользователя, хэширование пароля.