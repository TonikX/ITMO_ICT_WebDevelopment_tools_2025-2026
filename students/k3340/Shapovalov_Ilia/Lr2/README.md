# Лабораторная работа 2

Тема: потоки, процессы и асинхронность в Python.

## Архитектура

Структура сохранена в стиле ЛР1:

```text
src/time_manager_lab2/
├── domain          # dataclass-модели и enum-ы
├── application     # сценарии вычислений и парсинга
├── infra           # PostgreSQL, SQLAlchemy, HTTP-клиенты
├── presentation    # CLI
└── programs        # отдельные программы по условию
```

## Что реализовано

- сумма чисел от `1` до `10_000_000_000_000` через `threading`;
- та же задача через `multiprocessing`;
- та же задача через `asyncio`;
- параллельный парсинг страниц через `threading`;
- параллельный парсинг страниц через `multiprocessing`;
- параллельный парсинг страниц через `asyncio`;
- сохранение результатов парсинга в PostgreSQL в таблицу `parsed_pages`;
- замер времени выполнения каждого подхода;
- документация MkDocs;
- проверки `ruff`, `mypy`, `pytest`.

Для суммы используется формула арифметической прогрессии на диапазонах. Это позволяет честно разбить задачу на параллельные подзадачи и не ждать физического перебора `10^13` чисел.

## Запуск

```bash
uv sync
cp .env.example .env
docker compose up -d
```

Проверить сумму всеми подходами:

```bash
uv run lab2 sum --approach all
```

Запустить отдельные программы:

```bash
uv run lab2-sum-threading
uv run lab2-sum-multiprocessing
uv run lab2-sum-async
```

Запустить парсинг всеми подходами:

```bash
uv run lab2 parse --approach all
```

Отдельные программы парсинга:

```bash
uv run lab2-parse-threading
uv run lab2-parse-multiprocessing
uv run lab2-parse-async
```

## Проверки

```bash
uv run ruff format .
uv run ruff check .
uv run mypy src tests
uv run pytest -q
```

## Документация

```bash
uv run mkdocs serve
```

