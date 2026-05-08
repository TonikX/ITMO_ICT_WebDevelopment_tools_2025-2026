# Time Manager API

Лабораторная работа реализует серверное приложение на FastAPI для управления задачами, проектами и временем.

## Модели

| Таблица | Назначение |
| --- | --- |
| `users` | пользователи приложения |
| `projects` | проекты пользователя |
| `tasks` | задачи внутри проектов |
| `tags` | теги для классификации задач |
| `task_tags` | ассоциативная таблица many-to-many с дополнительным полем `note` |
| `time_entries` | записи о затраченном времени |

## Связи

- `users` -> `projects`: one-to-many.
- `projects` -> `tasks`: one-to-many.
- `tasks` -> `time_entries`: one-to-many.
- `tasks` <-> `tags`: many-to-many через `task_tags`.

## Эндпоинты

| Метод | Путь | Описание |
| --- | --- | --- |
| `POST` | `/auth/register` | регистрация пользователя |
| `POST` | `/auth/login` | выдача JWT-токена |
| `GET` | `/auth/me` | текущий пользователь |
| `GET` | `/auth/users` | список пользователей |
| `PATCH` | `/auth/change-password` | смена пароля |
| `POST` | `/projects` | создание проекта |
| `GET` | `/projects` | список проектов |
| `GET` | `/projects/{project_id}` | проект с вложенными задачами, тегами и временем |
| `PATCH` | `/projects/{project_id}` | обновление проекта |
| `DELETE` | `/projects/{project_id}` | удаление проекта |
| `POST` | `/tasks` | создание задачи |
| `GET` | `/tasks` | список задач |
| `GET` | `/tasks/{task_id}` | задача с вложенными объектами |
| `PATCH` | `/tasks/{task_id}` | обновление задачи |
| `DELETE` | `/tasks/{task_id}` | удаление задачи |
| `POST` | `/tasks/{task_id}/tags` | прикрепление тега к задаче |
| `POST` | `/tags` | создание тега |
| `GET` | `/tags` | список тегов |
| `POST` | `/time-entries` | создание записи времени |
| `GET` | `/time-entries` | список записей времени |
| `PATCH` | `/time-entries/{entry_id}` | обновление записи времени |
| `DELETE` | `/time-entries/{entry_id}` | удаление записи времени |

## Соединение с БД

```python
engine = create_engine(settings.database_url, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
```

Настройка берется из переменной окружения `DATABASE_URL`. Основной вариант для сдачи:

```text
postgresql+psycopg://postgres:postgres@localhost:5432/time_manager
```

PostgreSQL поднимается через `docker-compose.yml`:

```bash
docker compose up -d
uv run alembic upgrade head
```

## Ссылки на код

- `src/time_manager/presentation/main.py` - создание FastAPI-приложения и подключение роутеров.
- `src/time_manager/infra/persistence/models.py` - SQLAlchemy-модели.
- `src/time_manager/presentation/schemas.py` - Pydantic-схемы.
- `src/time_manager/infra/security.py` - хэширование пароля и JWT.
- `src/time_manager/application/use_cases.py` - сценарии приложения.
- `alembic/versions/20260508_0001_initial.py` - миграция БД.
