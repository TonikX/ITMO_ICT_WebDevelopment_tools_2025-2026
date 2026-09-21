# Лабораторная работа 1 и практические задания: серверное API

Выполнил: Недиков Михаил, K3339  

---

## Практические работы 1.1-1.3

### Практика 1.1 

- Проект и обработчики запросов построены по этапам практического задания
- Для временного хранилища подготовлены модели профессий и соответствующие методы API

### Практика 1.2 

- Проект и обработчики запросов построены по этапам практического задания
- Умения воинов представлены отдельными моделями и таблицей связей; ответ о воине содержит вложенный список умений

### Практика 1.3 

- Работа с конфигурацией и изменениями схемы БД организована следующим образом:
  - Добавлены `alembic.ini` и `migrations/*`.
  - Настроено чтение `DB_URL` из `.env`.
  - Пример конфигурации лабораторной хранится в `.env.txt`; env-файлы исключены через `.gitignore`.

---

## Лабораторная работа 1 (задание на 15 баллов)

### Используемый стек

- FastAPI
- SQLModel
- PostgreSQL (подключение настраивается через `DB_URL`)
- Alembic
- JWT (PyJWT)
- Хэширование паролей

### Модели

Файл: `app/models.py`

- `User`
- `Task`
- `Tag`
- `UserTaskAssignment` (ассоциативная сущность User ↔ Task)
- `TaskTag` (ассоциативная сущность Task ↔ Tag)

Допустимые значения приоритета и состояния задаются перечислениями:

- `TaskPriority` (low, medium, high)
- `TaskStatus` (todo, in_progress, done)

#### Выполнение критериев по структуре БД

- Таблиц: **5** (требование: 5+).
- `one-to-many`: `User → Task` (владелец задачи).
- `many-to-many`: `User ↔ Task` через `UserTaskAssignment`.
- `many-to-many`: `Task ↔ Tag` через `TaskTag`.
- Ассоциативная сущность `UserTaskAssignment` содержит поле связи `comment` (кроме FK).
- Ассоциативная сущность `TaskTag` содержит поле связи `is_primary` (кроме FK).

---

## Подключение к БД

Файл: `app/db.py`

```python
from sqlmodel import SQLModel, Session, create_engine
from app.core.config import DB_URL

engine = create_engine(DB_URL, echo=True)

def init_db() -> None:
    SQLModel.metadata.create_all(engine)

def get_session():
    with Session(engine) as session:
        yield session
```

## Pydantic-схемы

Файл: `app/schemas.py`

Схемы сгруппированы по сущностям и операциям API. Общие поля вынесены в базовые классы, от которых наследуются варианты для создания, чтения и обновления.

### Базовые перечисления

- `TaskStatus` (todo, in_progress, done)
- `TaskPriority` (low, medium, high)

### User-схемы

- `UserBase` — базовые поля (email, full_name)
- `UserCreate` — регистрация (наследует UserBase + password)
- `UserRead` — ответ сервера (добавляет id, is_active, created_at)
- `UserUpdate` — обновление данных (все поля опциональны)
- `PasswordChange` — смена пароля (old_password, new_password)
- `LoginRequest` — вход в систему (username, password)
- `TokenResponse` — JWT токен (access_token, token_type)

### Tag-схемы

- `TagBase` — базовые поля (name, color)
- `TagCreate` — создание тега
- `TagResponse` — ответ с id
- `TagUpdate` — обновление (опциональные поля)

### Task-схемы

- `TaskBase` — базовые поля задачи (title, description, deadline, priority, status, estimated_minutes, recurrence_rule)
- `TaskCreate` — создание задачи (наследует TaskBase)
- `TaskUpdate` — обновление (все поля опциональны)
- `TaskResponse` — ответ с id, owner_user_id, created_at
- `TaskListResponse` — пагинированный список задач (tasks + total)

### UserTaskAssignment-схемы

- `TaskAssignmentCreate` — назначение пользователя (task_id, user_id, comment)
- `TaskAssignmentResponse` — ответ с id, assigned_at и связанными данными

### TaskTag-схемы

- `TaskTagCreate` — привязка тега к задаче (task_id, tag_id, is_primary)
- `TaskTagResponse` — ответ с информацией о связи и вложенным объектом тега

### Настройка схем и связей

- Параметр `from_attributes = True` позволяет формировать ответы из ORM-объектов SQLModel.
- Взаимные ссылки схем `TaskResponse` и `UserResponse` разрешаются вызовом `model_rebuild()`.
- Типы полей с ограниченным набором значений берутся из перечислений `models.py`.
- Необязательные поля используют `Optional` и значение `None` по умолчанию.

---

## Маршруты API 

### Users

- `POST /users/register` — регистрация пользователя.
- `GET /users/me` — данные текущего пользователя.
- `GET /users/` — список всех пользователей.
- `GET /users/{user_id}` — получить пользователя по ID.
- `PATCH /users/{user_id}` — обновить данные пользователя.
- `PATCH /users/change-password` — смена пароля.

### Tasks

- `POST /tasks/` — создать задачу.
- `GET /tasks/` — список задач текущего пользователя (с фильтрацией по статусу и приоритету).
- `GET /tasks/{task_id}` — получить задачу.
- `PATCH /tasks/{task_id}` — обновить задачу.
- `DELETE /tasks/{task_id}` — удалить задачу.

### Tags

- `POST /tags/` — создать тег.
- `GET /tags/` — список всех тегов.
- `GET /tags/{tag_id}` — получить тег.
- `PATCH /tags/{tag_id}` — обновить тег.
- `DELETE /tags/{tag_id}` — удалить тег.

### TaskTags (связь задач и тегов)

- `POST /task-tags/` — привязать тег к задаче (с флагом `is_primary`).
- `GET /task-tags/task/{task_id}` — получить все теги задачи.
- `GET /task-tags/tag/{tag_id}` — получить все задачи с указанным тегом.
- `DELETE /task-tags/{task_id}/{tag_id}` — отвязать тег от задачи.

### Assignments (назначение пользователей на задачи)

- `POST /assignments/` — назначить пользователя на задачу (с комментарием).
- `GET /assignments/task/{task_id}` — получить всех назначенных на задачу пользователей.
- `GET /assignments/user/{user_id}` — получить все задачи, назначенные пользователю.
- `DELETE /assignments/{task_id}/{user_id}` — снять назначение пользователя с задачи.

---

## Авторизация и управление учётной записью

- Регистрация и авторизация пользователей.
- Генерация JWT токена.
- Аутентификация по JWT (через dependency `get_current_user`).
- Хэширование паролей.
- API для:
  - информации о текущем пользователе,
  - списка пользователей,
  - получения пользователя по ID,
  - обновления пользователя,
  - смены пароля.

---

## Схема базы данных и конфигурация окружения

- Конфигурация Alembic: `alembic.ini`, `migrations/*`.
- Начальная миграция: `migrations/versions/0001_initial.py`.
- .env файл:
  - исключение env: `.gitignore`,
  - использование при чтении глобальных переменных.

---

## Вывод

Результат работы — API планировщика задач. Оно объединяет учётные записи, задачи, теги и назначения пользователей в единую систему с JWT-аутентификацией.

Модели, схемы ответов, маршруты и зависимости FastAPI разнесены по отдельным модулям. Для хранения данных используется PostgreSQL, а изменения структуры описаны миграциями Alembic. API поддерживает регистрацию, проверку паролей по хэшу, операции CRUD и отбор задач по параметрам. Настройки читаются из `.env`; описание проекта оформлено как документация MkDocs.
