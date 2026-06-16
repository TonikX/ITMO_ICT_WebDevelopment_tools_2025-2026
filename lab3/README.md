# ЛР 3. Упаковка FastAPI в Docker. Источники данных. Очереди

## Архитектура

| Сервис   | Образ / сборка           | Порт | Роль                                           |
| -------- | ------------------------ | ---- | ---------------------------------------------- |
| `db`     | `postgres:16`            | 5432 | БД из ЛР1 (`travelmates_db`), том `pgdata`     |
| `parser` | сборка из `./parser`     | 8001 | парсер ЛР2 как HTTP-сервис: `POST /parse`      |
| `web`    | сборка из `..` (код ЛР1) | 8000 | приложение ЛР1 + шлюз `POST /parse` - `parser` |

## Запуск

```bash
cd lab3
docker compose up --build
```

- Swagger приложения: `http://localhost:8000/docs`
- Swagger парсера: `http://localhost:8001/docs`

## Объяснение

### Подзадача 1 - упаковка в Docker

- `db` - официальный образ `postgres:16`. Имя БД/пользователь/пароль задаются через `environment` (`POSTGRES_DB=travelmates_db`).
  Данные переживают перезапуск за счёт именованного тома `pgdata`. `healthcheck` (`pg_isready`) нужен, чтобы зависимые сервисы
  стартовали только после готовности БД.
- `web` - собирается из кода ЛР1 без его изменения. Родительская папка (`..`), чтобы Dockerfile мог скопировать и код ЛР1
  (`lab1/app`, `migrations`, `alembic.ini`), и тонкий шлюз `lab3/web/gateway.py`
- `parser` - собирается из `./parser`, минимальный образ: только `fastapi`, `uvicorn`, `psycopg2-binary`. Логика парсинга - из ЛР2
  (`urllib` + regex по `<title>` + сырой `INSERT`).
- `docker-compose.yml` оркеструет всё: сеть, порядок запуска, переменные окружения с адресами по именам сервисов (`@db:5432`,
  `http://parser:8001`).

### Подзадача 2 - вызов парсера из FastAPI

Эндпоинт-шлюз добавлен в приложение ЛР1 отдельным модулем `gateway.py`, который импортирует готовый `app.main:app` и довешивает
маршрут:

```python
@app.post("/parse")
def parse(url: str):
    response = requests.post(f"{PARSER_URL}/parse", params={"url": url}, timeout=30)
    response.raise_for_status()
    return response.json()
```
