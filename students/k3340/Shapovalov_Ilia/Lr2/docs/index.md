# Лабораторная работа 2

Лабораторная показывает разницу между `threading`, `multiprocessing` и `asyncio` на двух задачах:

- вычисление суммы чисел от `1` до `10_000_000_000_000`;
- параллельный парсинг веб-страниц с сохранением заголовков в PostgreSQL.

## Программы

| Файл | Назначение |
| --- | --- |
| `programs/sum_threading.py` | сумма через потоки |
| `programs/sum_multiprocessing.py` | сумма через процессы |
| `programs/sum_async.py` | сумма через `asyncio` |
| `programs/parse_threading.py` | парсинг через потоки |
| `programs/parse_multiprocessing.py` | парсинг через процессы |
| `programs/parse_async.py` | парсинг через `asyncio` |

## База данных

Результаты парсинга сохраняются в таблицу `parsed_pages`.

| Поле | Описание |
| --- | --- |
| `id` | идентификатор записи |
| `url` | адрес страницы |
| `title` | найденный HTML title |
| `approach` | подход: threading, multiprocessing или async |
| `status` | `ok` или `error` |
| `error` | текст ошибки, если запрос не удался |
| `fetched_at` | время сохранения |

## Команды

```bash
docker compose up -d
uv run lab2 sum --approach all
uv run lab2 parse --approach all
```

## Контрольные проверки

```bash
uv run ruff check .
uv run mypy src tests
uv run pytest -q
```

## Таблица времени

Фактическое время зависит от машины и сети. Команды CLI печатают таблицу вида:

| Подход | Задача | Результат |
| --- | --- | --- |
| threading | сумма | итоговая сумма и время |
| multiprocessing | сумма | итоговая сумма и время |
| async | сумма | итоговая сумма и время |
| threading | парсинг | количество сохраненных страниц и время |
| multiprocessing | парсинг | количество сохраненных страниц и время |
| async | парсинг | количество сохраненных страниц и время |

