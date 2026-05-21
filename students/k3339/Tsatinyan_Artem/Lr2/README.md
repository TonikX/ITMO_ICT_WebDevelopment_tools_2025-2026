# Лабораторная работа 2. Потоки, процессы и асинхронность

## Структура

- `sum_threading.py` - сумма чисел через `threading`
- `sum_multiprocessing.py` - сумма чисел через `multiprocessing`
- `sum_async.py` - сумма чисел через `asyncio`
- `parser_threading.py` - параллельный парсинг через потоки
- `parser_multiprocessing.py` - параллельный парсинг через процессы
- `parser_async.py` - асинхронный парсинг через `asyncio` и `aiohttp`
- `lab2_common/` - общие функции разбиения задач, HTTP, HTML-title parser и асинхронная запись в БД

## Настройка

```bash
pip install -r requirements.txt
```

По умолчанию используется база из первой лабораторной работы:

```env
DB_URL=postgresql://postgres:postgres@localhost/bookcrossing_lab1
```

Парсеры сохраняют заголовок страницы в таблицу `books`: `title` - заголовок страницы,
`author` - домен сайта, `description` - URL и способ парсинга. Запись в PostgreSQL
во всех трех парсерах выполняется через асинхронный драйвер `asyncpg`.

## Запуск

```bash
python sum_threading.py
python sum_multiprocessing.py
python sum_async.py

python parser_threading.py
python parser_multiprocessing.py
python parser_async.py
```

Документация с таблицами времени находится в `docs/lab_2/index.md`.

