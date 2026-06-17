# Авторизация

Аутентификация реализована на JWT (схема OAuth2 Password Bearer). Пароли хранятся
только в виде bcrypt-хэша, секреты и параметры токена читаются из переменных
окружения (`SECRET_KEY`, `ALGORITHM`, `ACCESS_TOKEN_EXPIRE_MINUTES`).

## JWT

- токен подписывается `SECRET_KEY` алгоритмом `HS256`;
- payload содержит идентификатор пользователя в поле `sub` и срок действия `exp`;
- зависимости `get_current_user` / `get_current_active_user` декодируют токен и
  возвращают активного пользователя.

## Регистрация

```http
POST /auth/register
{ "username": "igor", "email": "igor@example.com", "password": "secret123" }
```

Проверяется уникальность `username` и `email`. Пароль сохраняется хэшированным,
ответ — схема `UserPublic` (без `hashed_password`).

## Авторизация (логин)

```http
POST /auth/login        (form: username, password)
```
```json
{ "access_token": "<jwt>", "token_type": "bearer" }
```

Используется `OAuth2PasswordRequestForm`. В Swagger доступна кнопка **Authorize**.

## Получение текущего пользователя

```http
GET /users/me           (Authorization: Bearer <jwt>)
```

Возвращает данные текущего пользователя (`UserPublic`). Также доступен
`GET /users` — список пользователей в безопасной схеме (без хэша пароля).

## Смена пароля

```http
POST /users/change-password
{ "old_password": "secret123", "new_password": "newpass456" }
```

Требует авторизации, проверяет старый пароль через `verify_password` и сохраняет
новый bcrypt-хэш.
