# ЛР 1

## Тема: Разработка веб-приложения для поиска партнеров в путешествие.

---

## 1. Таблицы

| Таблица           | Описание                                    |
| ----------------- | ------------------------------------------- |
| `User`            | профиль (навыки, опыт, предпочтения), логин |
| `Trip`            | объявление о поездке                        |
| `TripParticipant` | участие пользователя в поездке              |
| `RoutePoint`      | точка маршрута поездки                      |
| `Message`         | обсуждение деталей поездки                  |
| `Tag`             | метки поездок                               |
| `TripTagLink`     | связующая таблица Trip с Tag                |

---

## 2. Подключение к БД (`app/database.py`)

```python
from collections.abc import Generator

from sqlmodel import Session, SQLModel, create_engine

from app.config import DATABASE_URL

engine = create_engine(DATABASE_URL, echo=True)


def init_db() -> None:
    import app.models
    SQLModel.metadata.create_all(engine)


def get_session() -> Generator[Session, None, None]:
    with Session(engine) as session:
        yield session
```

---

## 3. Модели (`app/models/`)

- **User**: пользователь. Поля: `id`, `email` (uniq, index), `hashed_password`, `full_name`, `bio`, `skills`, `experience`,
  `preferences`, `created_at`. Связи: `trips`, `participations`, `messages`.
- **Trip**. Поля: `id`, `title`, `origin` (index), `destination` (index), `start_date`, `end_date`, `duration_days`,
  `description`, `status` (`TripStatus`), `organizer_id` - user. Связи: `organizer`, `participants`, `route_points`, `messages`,
  `tags`.
- **TripParticipant**: участия юзеров. Поля: `id`, `trip_id` - Trip, `user_id` - User, `role` (`ParticipantRole`), `status`
  (`ParticipantStatus`), `note`, `joined_at`. Связи: `trip`, `user`.
- **RoutePoint**: точка маршрута. Поля: `id`, `trip_id` - trip, `order_index`, `place`, `arrival_date`, `note`. Связь: `trip`.
- **Message**: сообщение в обсуждении поездки. Поля: `id`, `trip_id` - Trip, `author_id` - User, `content`, `created_at`. Связи:
  `trip`, `author`.
- **Tag**: метка. Поля: `id`, `name` (uniq, index). Связь: `trips`.
- **TripTagLink** — связующая таблица Trip и Tag. Поля: `trip_id`, `tag_id`.

---

## 4. Хэширование и JWT вручную (`app/auth/security.py`)

Аутентификация по JWT на стандартной библиотеке `hmac` / `hashlib` / `base64`.

```python
def hash_password(password: str) -> str:               # PBKDF2-HMAC-SHA256
    salt = hashlib.sha256(SECRET_KEY.encode() + os.urandom(16)).digest()[:16]
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    return f"$pbkdf2_sha256$200000${b64(salt)}${b64(dk)}"


def create_access_token(subject: str | int) -> str:    # JWT HS256
    payload = {"sub": str(subject), "iat": ..., "exp": ...}
    signing_input = f"{b64url(header)}.{b64url(payload)}"
    signature = hmac.new(SECRET_KEY.encode(), signing_input.encode(), hashlib.sha256)
    return f"{signing_input}.{b64url(signature.digest())}"


def decode_access_token(token: str) -> dict:            # проверка подписи и exp вручную
    header_b64, payload_b64, sig_b64 = token.split(".")
    expected = hmac.new(SECRET_KEY.encode(), f"{header_b64}.{payload_b64}".encode(), hashlib.sha256).digest()
    if not hmac.compare_digest(b64url_decode(sig_b64), expected):
        raise TokenError("Invalid signature")
    payload = json.loads(b64url_decode(payload_b64))
    if payload["exp"] < now():
        raise TokenError("Token expired")
    return payload
```

---

## 5. Эндпоинты

### auth

| Метод | Путь                    | Описание                            |
| ----- | ----------------------- | ----------------------------------- |
| POST  | `/auth/register`        | регистрация, хэширование пароля     |
| POST  | `/auth/login`           | вход, выдача JWT                    |
| POST  | `/auth/change-password` | смена пароля по email + код `12345` |

### users

| Метод | Путь               | Описание             |
| ----- | ------------------ | -------------------- |
| GET   | `/users/me`        | текущий пользователь |
| PATCH | `/users/me`        | обновление профиля   |
| GET   | `/users`           | список пользователей |
| GET   | `/users/{user_id}` | пользователь по id   |

### trips

| Метод  | Путь               | Описание                                                                                           |
| ------ | ------------------ | -------------------------------------------------------------------------------------------------- |
| POST   | `/trips`           | создать поездку                                                                                    |
| GET    | `/trips`           | список поездок                                                                                     |
| GET    | `/trips/search`    | поиск попутчиков (origin, destination, даты, статус)                                               |
| GET    | `/trips/{trip_id}` | поездка с вложенными объектами (организатор, маршрут, участники с пользователями, сообщения, теги) |
| PATCH  | `/trips/{trip_id}` | изменение деталей (только организатор)                                                             |
| DELETE | `/trips/{trip_id}` | отмена/удаление (каскад)                                                                           |

### participants

| Метод  | Путь                                             | Описание                             |
| ------ | ------------------------------------------------ | ------------------------------------ |
| POST   | `/trips/{trip_id}/participants`                  | добавить попутчика                   |
| GET    | `/trips/{trip_id}/participants`                  | список участников с вложенным `user` |
| PATCH  | `/trips/{trip_id}/participants/{participant_id}` | изменить `role`/`status`/`note`      |
| DELETE | `/trips/{trip_id}/participants/{participant_id}` | удалить участника                    |

### route-points / messages / tags

| Метод        | Путь                             | Описание                             |
| ------------ | -------------------------------- | ------------------------------------ |
| POST/GET     | `/trips/{trip_id}/route-points`  | точки маршрута                       |
| PATCH/DELETE | `/route-points/{point_id}`       | изменить/удалить точку               |
| POST/GET     | `/trips/{trip_id}/messages`      | обсуждение (GET с вложенным автором) |
| POST/GET     | `/tags`                          | метки                                |
| POST/DELETE  | `/trips/{trip_id}/tags/{tag_id}` | привязать/отвязать метку             |

---

## 6. Запуск

```bash
python -m venv .venv && .venv\Scripts\activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Swagger UI: `http://localhost:8000/docs`.
