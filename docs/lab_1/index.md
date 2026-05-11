# Лабораторная работа 1. Буккросинг

## Описание

Реализовано серверное приложение на FastAPI для обмена книгами между пользователями.
Пользователь может зарегистрироваться, авторизоваться, добавить книги в свою библиотеку,
искать книги в библиотеках других пользователей и отправлять запросы на обмен.

## Ссылки на реализации

- [Практика 1](https://github.com/Ezhidzee/ITMO_ICT_WebDevelopment_tools_2025-2026/tree/lr1/students/k3339/Tsatinyan_Artem/Lr1/practice_1)
- [Практика 2](https://github.com/Ezhidzee/ITMO_ICT_WebDevelopment_tools_2025-2026/tree/lr1/students/k3339/Tsatinyan_Artem/Lr1/practice_2)
- [Практика 3](https://github.com/Ezhidzee/ITMO_ICT_WebDevelopment_tools_2025-2026/tree/lr1/students/k3339/Tsatinyan_Artem/Lr1/practice_3)
- [Финальная лабораторная работа](https://github.com/Ezhidzee/ITMO_ICT_WebDevelopment_tools_2025-2026/tree/lr1/students/k3339/Tsatinyan_Artem/Lr1/laboratory_work)

## Структура проекта

- `app/main.py` - точка входа FastAPI
- `app/models.py` - SQLModel-модели и схемы запросов/ответов
- `app/db/connection.py` - подключение к PostgreSQL
- `app/core/config.py` - загрузка переменных окружения
- `app/core/security.py` - ручное хэширование паролей и ручная генерация JWT
- `app/api/` - роутеры по предметным областям
- `migrations/` - Alembic-миграции

## Модели данных

В проекте используются 6 таблиц:

1. `users` - пользователи платформы
2. `books` - каталог книг
3. `genres` - жанры книг
4. `book_genre_links` - many-to-many связь между книгами и жанрами, содержит дополнительное поле `is_primary`
5. `library_items` - книги, которые пользователи добавили в свои библиотеки
6. `exchange_requests` - запросы на обмен книгами

Связи:

- `users -> library_items` : one-to-many
- `users -> exchange_requests` : one-to-many
- `books -> library_items` : one-to-many
- `books <-> genres` : many-to-many через `book_genre_links`
- `library_items -> exchange_requests` : one-to-many

## Подключение к базе данных

Строка подключения хранится в `.env`:

```env
DB_URL=postgresql://postgres:postgres@localhost/bookcrossing_lab1
SECRET_KEY=change-me-for-production
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Подключение реализовано в `app/db/connection.py`:

```python
from sqlmodel import Session, create_engine

from app.core.config import DB_URL

engine = create_engine(DB_URL, echo=True)


def get_session():
    with Session(engine) as session:
        yield session
```

## Миграции

Для миграций используется Alembic.

- текущая ревизия: `b5286cf43bf5`
- команда применения миграций:

```bash
alembic upgrade head
```

## Эндпоинты

### Аутентификация

- `POST /auth/register` - регистрация пользователя
- `POST /auth/login` - авторизация пользователя
- `GET /auth/me` - информация о текущем пользователе
- `PATCH /auth/change-password` - смена пароля

### Пользователи

- `GET /users` - список пользователей
- `GET /users/{user_id}` - профиль пользователя с его библиотекой
- `GET /users/me` - профиль текущего пользователя
- `PATCH /users/me` - обновление своего профиля
- `DELETE /users/me` - деактивация своего аккаунта

### Книги

- `GET /books` - список книг
- `GET /books/{book_id}` - книга с вложенными жанрами
- `POST /books` - создание книги
- `PATCH /books/{book_id}` - обновление книги
- `DELETE /books/{book_id}` - удаление книги

### Жанры

- `GET /genres` - список жанров
- `GET /genres/{genre_id}` - получить жанр
- `POST /genres` - создать жанр
- `PATCH /genres/{genre_id}` - обновить жанр
- `DELETE /genres/{genre_id}` - удалить жанр

### Связь книг и жанров

- `GET /book-genre-links` - список связей
- `POST /book-genre-links` - создать связь книги и жанра
- `DELETE /book-genre-links/{book_id}/{genre_id}` - удалить связь

### Библиотека пользователя

- `GET /library-items` - список экземпляров книг
- `GET /library-items/search` - поиск книг в библиотеках пользователей
- `GET /library-items/{item_id}` - экземпляр книги с владельцем и книгой
- `POST /library-items` - добавить книгу в свою библиотеку
- `PATCH /library-items/{item_id}` - изменить свой экземпляр книги
- `DELETE /library-items/{item_id}` - удалить свой экземпляр книги

### Запросы на обмен

- `GET /exchange-requests` - список запросов на обмен
- `GET /exchange-requests/{request_id}` - запрос с вложенными объектами
- `POST /exchange-requests` - создать запрос на обмен
- `PATCH /exchange-requests/{request_id}` - обновить запрос или изменить статус
- `DELETE /exchange-requests/{request_id}` - удалить запрос

## Примеры сценариев

### Регистрация

```json
{
  "full_name": "Artem Tsatinyan",
  "city": "Saint Petersburg",
  "email": "artem.lab1@example.com",
  "bio": "Reader and collector",
  "password": "secret123"
}
```

### Создание книги в библиотеке

```json
{
  "book_id": 1,
  "condition": "excellent",
  "is_available": true,
  "notes": "Perfect condition"
}
```

### Создание запроса на обмен

```json
{
  "requested_item_id": 1,
  "offered_item_id": 2,
  "message": "Interested in exchange"
}
```

## Проверка

Локально было проверено:

- запуск приложения через `uvicorn`
- работа `/docs`
- миграции `alembic upgrade head`
- сценарий регистрации и логина
- смена пароля
- создание книг, жанров и библиотечных экземпляров
- поиск по библиотеке
- создание и подтверждение запроса на обмен
