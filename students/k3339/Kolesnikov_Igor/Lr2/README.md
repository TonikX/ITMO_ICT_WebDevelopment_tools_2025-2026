# Лабораторная работа №2. Потоки, процессы и асинхронность

Реализация трёх подходов к конкурентности (threading, multiprocessing, asyncio)
на двух задачах:

- **Задача 1** — параллельное вычисление суммы чисел диапазона перебором;
- **Задача 2** — параллельный парсинг веб-страниц с сохранением в PostgreSQL.

Используется база данных из ЛР1 (`finance_db`). Таблицы ЛР1 не изменяются;
добавляется только новая таблица `parsedpage`.

## Структура

```
Lr2/
├── task1/
│   ├── threading_sum.py
│   ├── multiprocessing_sum.py
│   ├── async_sum.py
│   └── compare_task1.py
├── task2/
│   ├── threading_parser.py
│   ├── multiprocessing_parser.py
│   ├── async_parser.py
│   ├── compare_task2.py
│   ├── common.py
│   └── urls.py
├── database/
│   └── connection.py        # engine, get_session, модель ParsedPage
├── migrations/              # Alembic (только таблица parsedpage)
├── docs/
│   └── report.md
├── alembic.ini
├── requirements.txt
└── README.md
```

## Установка

```bash
cd Lr2
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Настройка подключения к БД

Создать файл `.env` (пример в `.env.example`):

```
DB_URL=postgresql://postgres:password@localhost/finance_db
```

URL читается через `os.getenv` в `database/connection.py`. Используется та же база,
что и в ЛР1.

Создать новую таблицу `parsedpage` миграцией Alembic:

```bash
alembic upgrade head
```

> Alembic в ЛР2 управляет только таблицей `parsedpage` (фильтр `include_object`)
> и хранит версии в отдельной таблице `alembic_version_lr2`, поэтому миграции ЛР1
> не затрагиваются.

## Запуск задачи 1

```bash
cd task1
python threading_sum.py
python multiprocessing_sum.py
python async_sum.py
```

## Запуск задачи 2

```bash
cd task2
python threading_parser.py
python multiprocessing_parser.py
python async_parser.py
```

## Запуск сравнения

```bash
# Задача 1
cd task1 && python compare_task1.py

# Задача 2
cd task2 && python compare_task2.py
```

Каждый модуль сравнения запускает все три реализации, замеряет время через
`time.perf_counter()` и печатает сравнительную таблицу. Подробный разбор и
таблицы результатов — в [docs/report.md](docs/report.md).
