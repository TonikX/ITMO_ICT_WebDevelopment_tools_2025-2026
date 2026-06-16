# Лабораторная работа 1

Студент: Камалов Руслан, К3341.

## Тема

Веб-приложение для буккросинга: пользователи публикуют книги, помечают их тегами и создают запросы на обмен.

## Модель данных

| Таблица | Назначение | Связи |
| --- | --- | --- |
| `user` | учетные записи пользователей | one-to-one с `profile`, one-to-many с `book` |
| `profile` | публичные данные пользователя | many-to-one с `user` |
| `category` | жанры и разделы книг | one-to-many с `book` |
| `book` | книги для обмена | many-to-one с `user`, many-to-one с `category`, many-to-many с `tag` |
| `tag` | тематические метки книг | many-to-many с `book` |
| `booktaglink` | ассоциативная сущность книги и тега | поле связи `relevance` |
| `exchangerequest` | запросы на обмен | many-to-one с `user`, many-to-one с `book` |
| `parsedpage` | результаты парсинга страниц | используется во второй и третьей лабораторных |

## API

| Метод | URL | Назначение |
| --- | --- | --- |
| `POST` | `/auth/register` | регистрация пользователя |
| `POST` | `/auth/login` | получение JWT |
| `GET` | `/auth/me` | данные текущего пользователя |
| `GET` | `/auth/users` | список пользователей |
| `PATCH` | `/auth/change-password` | смена пароля |
| `POST` | `/categories` | создание категории |
| `GET` | `/categories` | список категорий |
| `GET` | `/categories/{category_id}` | категория по id |
| `PATCH` | `/categories/{category_id}` | обновление категории |
| `DELETE` | `/categories/{category_id}` | удаление категории |
| `POST` | `/tags` | создание тега |
| `GET` | `/tags` | список тегов |
| `POST` | `/tags/links` | создание связи книги и тега с `relevance` |
| `DELETE` | `/tags/{tag_id}` | удаление тега |
| `POST` | `/books` | создание книги |
| `GET` | `/books` | список книг с вложенными владельцем, категорией и тегами |
| `GET` | `/books/{book_id}` | книга по id с вложенными объектами |
| `PATCH` | `/books/{book_id}` | обновление книги |
| `DELETE` | `/books/{book_id}` | удаление книги |
| `POST` | `/exchanges` | создание запроса на обмен |
| `GET` | `/exchanges` | список своих запросов |
| `PATCH` | `/exchanges/{exchange_id}` | изменение статуса запроса владельцем книги |

## Запуск

```bash
cp .env.example .env
docker compose up --build
```

Документация API доступна по адресу `http://localhost:8000/docs`.
