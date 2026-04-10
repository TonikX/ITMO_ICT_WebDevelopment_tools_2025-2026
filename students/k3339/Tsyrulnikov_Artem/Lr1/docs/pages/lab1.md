## Лабораторная работа 1: Реализация серверного приложения FastAPI

Вместо реализации лабораторной работы по одной из предложенных тем, отчёт составлен на основе существующего production-проекта **tgex-backend** — серверного приложения для управления рекламными размещениями в Telegram-каналах. Стек: Python 3.13, FastAPI, Tortoise ORM, PostgreSQL, aerich, JWT.

## Задание на 9 баллов

## 1. Таблицы с помощью ORM и PostgreSQL

ORM-модели определены в `src/domain/`. Все наследуются от базового класса с UUID и временными метками:

```python
# src/domain/base.py
class TimestampedModel(Model):
    id = fields.UUIDField(pk=True)
    created_at = fields.DatetimeField(auto_now_add=True)
    updated_at = fields.DatetimeField(auto_now=True)
    deleted_at = fields.DatetimeField(null=True)

    class Meta:
        abstract = True
```

_Пример модели с ForeignKey, Enum и unique-ограничением_

```python
# src/domain/project.py
class ProjectStatus(str, enum.Enum):
    ACTIVE = 'active'
    INACTIVE = 'inactive'
    ARCHIVED = 'archived'

class Project(TimestampedModel):
    status = fields.CharEnumField(ProjectStatus, default=ProjectStatus.ACTIVE)

    channel = fields.ForeignKeyField(
        'models.Channel', related_name='projects', on_delete=fields.CASCADE, index=True
    )
    workspace = fields.ForeignKeyField(
        'models.Workspace', related_name='projects', on_delete=fields.CASCADE, index=True
    )

    class Meta:
        table = 'project'
        unique_together = (('workspace_id', 'channel_id'),)
```

_Пример модели с JSON-полем и несколькими FK_

```python
# src/domain/creative.py
class Creative(TimestampedModel):
    name = fields.CharField(max_length=255)
    text = fields.TextField()
    buttons = fields.JSONField(default=list)
    status = fields.CharEnumField(CreativeStatus, default=CreativeStatus.ACTIVE)
    tag = fields.CharEnumField(CreativeTag, default=CreativeTag.TESTING)

    project = fields.ForeignKeyField(
        'models.Project', related_name='creatives', on_delete=fields.CASCADE, index=True
    )
    created_by_user = fields.ForeignKeyField(
        'models.User', related_name='created_creatives', on_delete=fields.SET_NULL, null=True, index=True
    )

    class Meta:
        table = 'creative'
```

Всего в проекте **17 таблиц** и **14 Enum-типов**.

## 2. CRUD API

_Пример полного CRUD — креативы_

```python
# src/controller/http_v1/creatives.py

@creatives_router.get('')
async def list_creatives(workspace_id: uuid.UUID, ...) -> Page[dto.CreativeOutput]: ...

@creatives_router.get('/{creative_id}')
async def get_creative(creative_id: uuid.UUID, ...) -> dto.CreativeOutput: ...

@creatives_router.post('')
async def create_creative(request: dto.CreateCreativeInput, ...) -> dto.CreativeOutput: ...

@creatives_router.patch('/{creative_id}')
async def update_creative(creative_id: uuid.UUID, request: dto.UpdateCreativeInput, ...) -> dto.CreativeOutput: ...

@creatives_router.delete('/{creative_id}')
async def delete_creative(creative_id: uuid.UUID, ...) -> None: ...
```

Полный CRUD реализован для workspaces, creatives, placements. Частичный — для projects, channels, members, invites. Всего **30+ эндпоинтов**.

## 3. Вложенные объекты (one-to-many и many-to-many)

_One-to-many — Placement содержит вложенный PlacementPost, который содержит вложенный Post_

```python
# src/dto/purchase.py
class PlacementWithPostsOutput(PlacementOutput):
    placement_post: PlacementPostOutput | None = None

class PlacementPostOutput(pydantic.BaseModel):
    id: uuid.UUID
    status: PlacementPostStatus
    subscriptions_count: int
    views_count: int | None
    post: PostOutput                  # вложенный объект
```

_Many-to-many — User и Workspace связаны через WorkspaceUser_

```python
# src/dto/workspace.py
class WorkspaceMemberOutput(pydantic.BaseModel):
    id: uuid.UUID
    status: domain.WorkspaceUserStatus
    user: WorkspaceMemberUserOutput                  # вложенный объект
    permissions: list[WorkspacePermissionOutput]     # вложенный массив

class WorkspacePermissionOutput(pydantic.BaseModel):
    key: domain.PermissionKey
    scopes: list[WorkspacePermissionScopeOutput]     # ещё один вложенный массив
```

_Prefetch для предотвращения N+1 запросов_

```python
# src/adapter/postgres.py
@staticmethod
async def get_workspace_members(workspace_id: UUID) -> list[domain.WorkspaceUser]:
    return (
        await domain.WorkspaceUser.filter(workspace_id=workspace_id)
        .prefetch_related('workspace', 'user__telegram_user', 'permissions', 'permission_scopes')
        .order_by('created_at')
        .all()
    )
```

## 4. Система миграций

Используется **aerich** — инструмент миграций для Tortoise ORM. Конфигурация:

```toml
# pyproject.toml
[tool.aerich]
tortoise_orm = "shared.datebase_base.TORTOISE_ORM"
location = "./migrations"
```

_Простая миграция — добавление колонки_

```python
# migrations/models/6_20260120222211_add_workspace_avatar.py
RUN_IN_TRANSACTION = True

async def upgrade(db: BaseDBAsyncClient) -> str:
    return """ALTER TABLE "workspace" ADD "avatar_s3_key" VARCHAR(512);"""

async def downgrade(db: BaseDBAsyncClient) -> str:
    return """ALTER TABLE "workspace" DROP COLUMN "avatar_s3_key";"""
```

_Сложная миграция — рефакторинг таблиц с переносом данных_

```python
# migrations/models/2_20260115142040_refactor_purchase_to_placement_post.py
async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        ALTER TABLE "placement" RENAME TO "old_placement";
        CREATE TABLE "placement" (...);
        INSERT INTO "placement" (...) SELECT ... FROM "purchase_channel" pc
            JOIN "purchase" p ON pc.purchase_id = p.id;
        CREATE TABLE "placement_post" (...);
        INSERT INTO "placement_post" (...) SELECT ... FROM "old_placement" ...;
        DROP TABLE "old_placement";
        DROP TABLE "purchase_channel";
        DROP TABLE "purchase";
    """
```

Всего в проекте **19 миграций**.

## 5. Аннотация типов

_В API-эндпоинтах — типизированные параметры, тело запроса и ответ_

```python
# src/controller/http_v1/workspaces.py
@workspaces_router.post('')
async def create_workspace(
    request: dto.CreateWorkspaceInput,
    current_user: Annotated[JWTPayload, Depends(deps.get_current_user)],
) -> dto.CreateWorkspaceOutput:
    return await deps.get_usecase().create_workspace(current_user.user_id, request)
```

_В DTO — Pydantic-модели_

```python
# src/dto/creative.py
class CreateCreativeInput(pydantic.BaseModel):
    name: str
    text: str
    media_items: list[CreativeMediaInput] = pydantic.Field(default_factory=list)
    buttons: list[CreativeButton] = pydantic.Field(default_factory=list)
    tag: domain.CreativeTag | None = None
```

Включён `mypy --strict`:

```toml
# pyproject.toml
[tool.mypy]
strict = true
```

## 6. Файловая структура проекта

```
src/
├── domain/        # ORM-модели (17 таблиц)
├── adapter/       # Реализации (Postgres, JWT, S3, Telegram)
├── usecase/       # Бизнес-логика
├── controller/    # HTTP-эндпоинты (тонкий слой роутинга)
├── dto/           # Pydantic-модели запросов/ответов
├── config.py      # Конфигурация (Pydantic Settings)
├── deps.py        # FastAPI-зависимости
└── main.py        # Точка входа, сборка DI
```

Каждый слой отвечает за свою задачу: модели не знают про HTTP, use cases не знают про FastAPI, контроллеры не содержат бизнес-логику.

---

## Задание на 15 баллов

## 7. Авторизация и регистрация

Регистрация происходит автоматически при первом входе через Telegram-бота. Создаётся одноразовый login-токен (10 минут):

```python
# src/usecase/auth/create_telegram_login_token.py
async def create_telegram_login_token(self: 'Usecase', telegram_id: int) -> str:
    telegram_user = await self.database.get_telegram_user(telegram_id=telegram_id)
    if not telegram_user:
        telegram_user = domain.TelegramUser(telegram_id=telegram_id)
        await self.database.create_telegram_user(telegram_user)

    user = await self.database.get_user(telegram_id=telegram_id)
    if not user:
        user = domain.User(telegram_user=telegram_user)
        await self.database.create_user(user)

    token = secrets.token_urlsafe(32)
    expires_at = timezone.now() + datetime.timedelta(minutes=10)
    login_token = domain.LoginToken(token=token, user=user, expires_at=expires_at)
    await self.database.create_login_token(login_token)
    return token
```

## 8. Генерация JWT-токенов

```python
# src/adapter/jwt.py
class JWT(JWTBase, JWTEncoder):
    def encode_access_token(self, user_id: uuid.UUID, telegram_id: int, username: str | None = None) -> str:
        payload = {
            'sub': str(user_id),
            'telegram_id': telegram_id,
            'username': username,
            'exp': datetime.datetime.now(datetime.UTC) + datetime.timedelta(
                minutes=self.config.ACCESS_TOKEN_EXPIRE_MINUTES  # 7 дней
            ),
            'type': 'access',
        }
        return jwt.encode(payload, self.config.SECRET_KEY, algorithm=self.config.ALGORITHM)  # HS256
```

## 9. Аутентификация по JWT

Реализована вручную через FastAPI `Depends` + `HTTPBearer`:

```python
# src/deps.py
security = HTTPBearer()

def get_current_user(credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)]) -> JWTPayload:
    token = credentials.credentials
    jwt_decoder = JWT(settings.jwt)
    try:
        return jwt_decoder.decode_access_token(token)
    except ValueError as e:
        raise HTTPException(status_code=401, detail=str(e), headers={'WWW-Authenticate': 'Bearer'}) from e
```

_Валидация токена — подпись, срок действия, тип, subject_

```python
# src/adapter/jwt.py
def decode_access_token(self, token: str) -> JWTPayload:
    try:
        payload = jwt.decode(token, self.config.SECRET_KEY, algorithms=[self.config.ALGORITHM])
        if payload.get('type') != 'access':
            raise ValueError('Invalid token type')
        user_id = payload.get('sub')
        if not user_id:
            raise ValueError('Token missing subject')
        return JWTPayload(
            user_id=uuid.UUID(user_id),
            telegram_id=payload['telegram_id'],
            username=payload.get('username'),
        )
    except jwt.ExpiredSignatureError as e:
        raise ValueError('Token has expired') from e
    except jwt.InvalidTokenError as e:
        raise ValueError('Invalid token') from e
```

## 10. API-методы для пользователя

_Информация о текущем пользователе_

```python
# src/controller/http_v1/auth.py
@auth_router.get('/me')
async def get_me(
    current_user: Annotated[JWTPayload, Depends(deps.get_current_user)],
) -> dto.UserOutput:
    return await deps.get_usecase().get_me(user_id=current_user.user_id)
```

_Список пользователей и управление правами_

```python
# src/controller/http_v1/workspace_members.py
@workspace_members_router.get('/me')
async def get_current_member(...) -> dto.WorkspaceMemberOutput: ...

@workspace_members_router.get('')
async def list_members(...) -> Page[dto.WorkspaceMemberOutput]: ...

@workspace_members_router.put('/{workspace_user_id}/permissions')
async def update_permissions(...) -> dto.WorkspaceMemberOutput: ...
```

## 11. Реализация вручную

Аутентификация написана без сторонних auth-библиотек (без FastAPI-Users, authlib и т.п.). Используются только:

- **PyJWT** — кодирование/декодирование JWT
- **`secrets.token_urlsafe()`** — генерация login-токенов
- Стандартные средства FastAPI (`Depends`, `HTTPBearer`, `HTTPException`)

_Примечание:_ в проекте используется Telegram-аутентификация, поэтому пароли не применяются. Безопасность обеспечивается одноразовыми login-токенами (10 минут, `secrets.token_urlsafe(32)`), верифицированными через Telegram-аккаунт.

## Выводы

В проекте tgex-backend реализовано полноценное серверное приложение на FastAPI: 17 ORM-моделей с PostgreSQL, 30+ API-эндпоинтов с полными CRUD-операциями, 19 миграций базы данных, типизация через Pydantic и mypy strict, JWT-аутентификация реализованная вручную. Проект использует многослойную архитектуру с Dependency Injection через Protocol и транзакционное управление базой данных.
