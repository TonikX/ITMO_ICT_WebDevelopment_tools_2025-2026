# Лабораторная работа 1

**Выполнил:** Никифоров Максим, группа K3339  
**Тема:** серверное приложение для управления личными финансами.

## Назначение и технологии

Сервис позволяет регистрироваться, вести счета, доходы и расходы, распределять операции по категориям и тегам, устанавливать бюджеты и финансовые цели, получать отчёт за период. Использованы FastAPI, Pydantic, SQLAlchemy 2, PostgreSQL, Alembic, bcrypt, JWT и Docker Compose.

Точка входа — `app/main.py`. Роутеры находятся в `app/api/routers`, входные и выходные схемы — в `app/schemas`, ORM-таблицы — в `app/models`, настройки и JWT — в `app/core`. Перед запуском API команда `alembic upgrade head` применяет миграции.

```text
HTTP-запрос → FastAPI → Pydantic-схема → dependency JWT/Session
             → роутер → SQLAlchemy → PostgreSQL → response_model → JSON
```

## Схема базы данных

| Таблица | Основные поля и назначение |
|---|---|
| `users` | пользователь, хэш пароля, признаки активности и администратора |
| `accounts` | счёт пользователя, валюта и начальный остаток |
| `categories` | смысловая категория: «Продукты», «Переводы» и т. п. |
| `transactions` | сумма, `income/expense`, дата, счёт и категория |
| `budgets` | лимит по категории и периоду |
| `goals` | финансовая цель, текущая и требуемая сумма |
| `tags` | пользовательская метка операции |
| `transaction_tags` | связь операции и тега, дополнительные поля `note`, `tagged_at` |
| `parsed_pages` | результаты парсинга из ЛР2 и ЛР3 |

Связи one-to-many:

- `User → Accounts, Categories, Transactions, Budgets, Goals, Tags`;
- `Account → Transactions`;
- `Category → Transactions, Budgets`.

Связь many-to-many: `Transaction ↔ Tag` через ассоциативную сущность `TransactionTag`. Поля `note` и `tagged_at` характеризуют саму связь, кроме двух внешних ключей.

```text
User 1 ── * Account 1 ── * Transaction * ── 1 Category
                              *
                         TransactionTag
                         (note, tagged_at)
                              *
                              1 Tag
```

Категория не определяет знак операции: одна категория `Переводы` подходит для входящего и исходящего перевода. `Transaction.kind=income` прибавляет положительную сумму, `expense` вычитает. Баланс равен `initial_balance + income - expense`; операция отклоняется с `409 Conflict`, если остаток станет отрицательным.

## Подключение к PostgreSQL

URL берётся из переменной окружения. На каждый запрос dependency создаёт одну SQLAlchemy Session и гарантированно закрывает её:

```python
settings = get_settings()
engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

Alembic хранит версию схемы в PostgreSQL и выполняет `upgrade()` для обновления и `downgrade()` для отката.

## API

| Метод и путь | Назначение |
|---|---|
| `GET /health` | проверка состояния сервера |
| `POST /api/v1/auth/register` | регистрация и хэширование пароля |
| `POST /api/v1/auth/login` | проверка пароля и выдача JWT |
| `GET /api/v1/users/me` | профиль текущего пользователя с вложенными объектами |
| `GET /api/v1/users` | список пользователей |
| `POST /api/v1/users/me/change-password` | смена пароля |
| `POST, GET /api/v1/accounts` | создание и список счетов |
| `GET, PATCH, DELETE /api/v1/accounts/{id}` | чтение, изменение и удаление счёта |
| `POST, GET /api/v1/categories` | создание и список категорий |
| `GET, PATCH, DELETE /api/v1/categories/{id}` | CRUD категории |
| `POST, GET /api/v1/tags` | создание и список тегов |
| `GET, PATCH, DELETE /api/v1/tags/{id}` | CRUD тега |
| `POST, GET /api/v1/transactions` | создание и список операций с вложенными объектами |
| `GET, PATCH, DELETE /api/v1/transactions/{id}` | CRUD операции |
| `POST, GET /api/v1/budgets` | создание и список бюджетов |
| `GET /api/v1/budgets/status` | потрачено, остаток лимита и превышение |
| `GET, PATCH, DELETE /api/v1/budgets/{id}` | CRUD бюджета |
| `POST, GET /api/v1/goals` | создание и список целей |
| `GET, PATCH, DELETE /api/v1/goals/{id}` | CRUD цели |
| `GET /api/v1/reports/summary` | доходы, расходы и группировка трат за период |

Регистрация и вход публичные. В защищённых ручках dependency `CurrentUser` читает `Authorization: Bearer <JWT>`, проверяет подпись и срок токена, загружает активного пользователя. Доступ к финансовым объектам дополнительно ограничивается условием `object.user_id == current_user.id`.

## Запуск

```bash
cp .env.example .env
# Записать в JWT_SECRET результат: openssl rand -hex 48
docker compose up --build
```

Swagger UI: `http://localhost:8000/docs`.

