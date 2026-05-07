## Лабораторная работа 3: Docker, источники данных, очереди

Развёрнутый стек из FastAPI-приложения с CRUD по книгам, отдельного парсер-сервиса, Postgres, NATS-брокера и taskiq-воркера со scheduler'ом. Стек: Python 3.14, FastAPI, Tortoise ORM, PostgreSQL, NATS, **taskiq + taskiq-nats** (вместо Celery+Redis — Celery нативно не поддерживает NATS), Docker Compose. Архитектура — clean architecture (domain / dto / adapter / usecase / controller).

## Подзадача 1. Упаковка в Docker

Стек состоит из 5 контейнеров. Все Python-сервисы собираются `uv` поверх slim-образа `python3.14-bookworm`.

_Dockerfile сервисов FastAPI (api и parser идентичны по структуре)_

```dockerfile
# lab3/Dockerfile.api
FROM ghcr.io/astral-sh/uv:python3.14-bookworm-slim
WORKDIR /app
ENV UV_LINK_MODE=copy UV_COMPILE_BYTECODE=1

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

COPY shared ./shared
COPY api ./api

EXPOSE 8000
CMD ["uv", "run", "uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

_docker-compose.yml — 5 сервисов_

```yaml
# lab3/docker-compose.yml
services:
  db:
    image: postgres:17-alpine
    environment:
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: postgres
      POSTGRES_DB: books
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d books"]
    volumes:
      - db_data:/var/lib/postgresql/data

  nats:
    image: nats:2.10-alpine
    command: ["-js", "-m", "8222"]

  parser:
    build: { context: ., dockerfile: Dockerfile.parser }
    ports: ["8002:8000"]

  api:
    build: { context: ., dockerfile: Dockerfile.api }
    environment: &api_env
      DB_URL: postgres://postgres:postgres@db:5432/books
      PARSER_URL: http://parser:8000
      NATS_URL: nats://nats:4222
    ports: ["8000:8000"]
    depends_on:
      db:    { condition: service_healthy }
      nats:  { condition: service_started }
      parser:{ condition: service_started }

  worker:
    build: { context: ., dockerfile: Dockerfile.api }
    command: ["uv", "run", "taskiq", "worker", "api.tasks:broker"]
    environment: *api_env
    depends_on:
      db:   { condition: service_healthy }
      nats: { condition: service_started }

  scheduler:
    build: { context: ., dockerfile: Dockerfile.api }
    command: ["uv", "run", "taskiq", "scheduler", "api.tasks:scheduler"]
    environment: *api_env
    depends_on:
      nats: { condition: service_started }

volumes:
  db_data:
```

`api`, `worker` и `scheduler` собираются из одного образа `Dockerfile.api`, но запускаются с разными командами — типичный приём для очередей.

## Подзадача 2. Вызов парсера из FastAPI (синхронный, по HTTP)

Парсер вынесен в отдельный сервис. У него один эндпоинт:

```python
# lab3/parser/main.py
@app.post("/parse")
async def parse(url: str) -> ParsedBook:
    resp = await _client.get(url)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")
    title = soup.find("h1").get_text(strip=True)
    price_tag = soup.find("p", class_="price_color")
    price = price_tag.get_text(strip=True) if price_tag else None
    return ParsedBook(title=title, price=price, url=url)
```

API ходит к парсеру через httpx-клиент (адаптер):

```python
# lab3/api/adapter/parser.py
class ParserClient:
    def __init__(self, base_url: str) -> None:
        self._client = httpx.AsyncClient(timeout=30)
        self._base_url = base_url.rstrip("/")

    async def parse(self, url: str) -> ParsedBook:
        resp = await self._client.post(f"{self._base_url}/parse", params={"url": url})
        resp.raise_for_status()
        return ParsedBook.model_validate(resp.json())
```

_Use case — дёргаем парсер, сохраняем в БД через CRUD_

```python
# lab3/api/usecase/book/parse_book.py
async def parse_book(self: "Usecase", input: dto.ParseInput) -> dto.BookOutput:
    parsed = await self.parser.parse(input.url)
    create_input = dto.CreateBookInput(title=parsed.title, price=parsed.price, url=parsed.url)
    return await self.create_book(input=create_input)
```

_Эндпоинт_

```python
# lab3/api/controller/http_v1/parse.py
@parse_router.post("")
async def parse_sync(request: dto.ParseInput) -> dto.BookOutput:
    return await deps.get_usecase().parse_book(input=request)
```

## Подзадача 3. Очередь — taskiq + NATS

Celery нативно NATS не умеет (только Redis/RabbitMQ), а у нас уже есть NATS — поэтому используется **taskiq** с адаптером `taskiq-nats`. Всё, что было бы в Celery (broker, task, beat-scheduler), получается через taskiq.

_Объявление брокера и задач_

```python
# lab3/api/tasks.py
broker = NatsBroker(
    servers=[settings.nats.URL],
    subject=settings.nats.PARSE_SUBJECT,
    queue="taskiq-workers",   # без queue group NATS делает фан-аут на всех подписчиков
)
scheduler = TaskiqScheduler(broker=broker, sources=[LabelScheduleSource(broker)])


@broker.on_event(TaskiqEvents.WORKER_STARTUP)
async def on_worker_startup(state: TaskiqState) -> None:
    postgres = Postgres(settings.db)
    parser = ParserClient(base_url=settings.parser.URL)
    await postgres.connect()
    state.usecase = Usecase(database=postgres, parser=parser)
    state.postgres, state.parser = postgres, parser


@broker.task(task_name="parse_book")
async def parse_book_task(url: str) -> str:
    state = parse_book_task.broker.state
    book = await state.usecase.parse_book(input=dto.ParseInput(url=url))
    log.info("Parsed book", extra={"url": url, "title": book.title, "price": book.price})
    return book.title


@broker.task(task_name="periodic_seed", schedule=[{"cron": "* * * * *"}])
async def periodic_seed() -> int:
    for url in CATALOGUE_URLS:
        await parse_book_task.kiq(url)
    return len(CATALOGUE_URLS)
```

_Эндпоинт async-парсинга — кладёт задачу в очередь и сразу возвращает 202_

```python
# lab3/api/usecase/book/parse_book.py
async def parse_book_async(self: "Usecase", input: dto.ParseInput) -> dto.ParseAsyncOutput:
    from api.tasks import parse_book_task
    await parse_book_task.kiq(input.url)
    return dto.ParseAsyncOutput(url=input.url)


# lab3/api/controller/http_v1/parse.py
@parse_router.post("/async", status_code=status.HTTP_202_ACCEPTED)
async def parse_async(request: dto.ParseInput) -> dto.ParseAsyncOutput:
    return await deps.get_usecase().parse_book_async(input=request)
```

_Идемпотентность `create_book` на случай гонки (два воркера получили один URL)_

```python
# lab3/api/usecase/book/create_book.py
async def create_book(self: "Usecase", input: dto.CreateBookInput) -> dto.BookOutput:
    existing = await self.database.get_book_by_url(url=input.url)
    if existing:
        existing.title, existing.price = input.title, input.price
        await self.database.update_book(existing)
        return dto.BookOutput(...)

    book = domain.Book(title=input.title, price=input.price, url=input.url)
    try:
        await self.database.create_book(book)
    except IntegrityError:
        existing = await self.database.get_book_by_url(url=input.url)
        ...
```

### Периодические задачи

Через `LabelScheduleSource` taskiq читает `schedule=[{"cron": "* * * * *"}]` прямо с декоратора `@broker.task`. В контейнере `scheduler` запускается `taskiq scheduler api.tasks:scheduler`, который раз в минуту публикует `periodic_seed`. Воркер её подхватывает и через `parse_book_task.kiq(url)` ставит в очередь N URL для фактического парсинга — реализуя классический шаблон **fan-out: один scheduler-tick → N задач воркерам**.

## Архитектура (clean architecture)

```
lab3/
├── docker-compose.yml
├── Dockerfile.api / Dockerfile.parser
├── api/
│   ├── domain/        # Tortoise-модели: Book, BookNotFound
│   ├── dto/           # pydantic Input/Output
│   ├── adapter/       # postgres.py (Tortoise wrapper), parser.py (httpx client)
│   ├── usecase/       # @dataclass Usecase + book/{create,get,update,delete,parse}_book.py
│   ├── controller/    # FastAPI routers (тонкий слой)
│   ├── tasks.py       # taskiq broker + tasks + scheduler
│   ├── deps.py        # singleton Usecase
│   ├── config.py      # pydantic-settings (env-driven)
│   └── main.py        # composition root + FastAPI app
├── parser/
│   └── main.py        # отдельное FastAPI-приложение с POST /parse
└── shared/logger/     # цветной форматтер логов
```

## API эндпоинты

| Метод  | Путь                        | Что делает                                         |
|--------|-----------------------------|----------------------------------------------------|
| GET    | `/api/v1/books`             | список книг                                        |
| POST   | `/api/v1/books`             | создать книгу (upsert по URL)                      |
| GET    | `/api/v1/books/{id}`        | получить книгу                                     |
| PATCH  | `/api/v1/books/{id}`        | обновить                                           |
| DELETE | `/api/v1/books/{id}`        | удалить                                            |
| POST   | `/api/v1/parse`             | синхронный парсинг (api → parser HTTP → DB → 200)  |
| POST   | `/api/v1/parse/async`       | в очередь NATS, ответ 202; воркер парсит в фоне    |

## Запуск

```bash
cd lab3
docker compose up -d --build

# синхронный парсинг — api → parser HTTP → DB
curl -X POST http://127.0.0.1:8000/api/v1/parse \
  -H 'content-type: application/json' \
  -d '{"url":"http://books.toscrape.com/catalogue/sharp-objects_997/index.html"}'

# асинхронный — кладём в NATS-очередь, обрабатывается воркером в фоне
curl -X POST http://127.0.0.1:8000/api/v1/parse/async \
  -H 'content-type: application/json' \
  -d '{"url":"http://books.toscrape.com/catalogue/soumission_998/index.html"}'

curl http://127.0.0.1:8000/api/v1/books
docker compose logs -f
docker compose down
```

_Пример ответов:_

```json
// POST /api/v1/parse  → 200 OK
{"id":"...","title":"Sharp Objects","price":"£47.82","url":"..."}

// POST /api/v1/parse/async  → 202 Accepted
{"status":"queued","url":"http://books.toscrape.com/.../soumission_998/..."}

// GET /api/v1/books  → 200 OK (через 3 секунды обе книги в БД)
[{"title":"Sharp Objects",...},{"title":"Soumission",...}]
```

## Выводы

Сервисы изолированы и масштабируются независимо: api отвечает на HTTP, parser делает только парсинг (легко заменить или горизонтально масштабировать), worker обрабатывает очередь, scheduler шлёт периодические задачи. NATS как брокер легче Redis+Celery в эксплуатации (один контейнер, JetStream опционален), а taskiq даёт привычный API очередей с удобным `LabelScheduleSource` для cron-задач. Добавление async-эндпоинта поверх sync — это буквально один `parse_book_task.kiq(url)`, остальное — общая логика парсинга и сохранения, переиспользуемая обоими путями.
