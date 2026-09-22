# Лабораторная работа 2 — потоки, процессы, асинхронность

Шесть программ, решающих две задачи тремя способами: `threading`,
`multiprocessing` и `asyncio`.

1. **Задача 1** — сумма чисел от 1 до N, разбитая на параллельные подзадачи.
2. **Задача 2** — параллельный парсинг страниц про личные финансы с записью в
   базу ЛР1 (таблица `parsed_page`).

## Подготовка

База берётся из ЛР1 — отдельную поднимать не нужно:

```bash
cd ../lab1 && docker compose up -d && alembic upgrade head && cd ../lab2
```

```bash
cp .env-example .env
pip install -r requirements.txt
```

## Запуск

Все программы запускаются **как модули** из папки `lab2` — так импорты
`common.*` работают без возни с `sys.path`:

```bash
python -m task1.threading_sum            # -n 1000000000 -w 12 по умолчанию
python -m task1.multiprocessing_sum -n 100000000 -w 4
python -m task1.async_sum                # чистые корутины
python -m task1.async_sum --to-thread    # то же, но через пул потоков

python -m task2.threading_parser
python -m task2.multiprocessing_parser
python -m task2.async_parser
```

Сравнительные таблицы для отчёта:

```bash
python run_all.py --repeat 3     # каждая программа в своём процессе, в таблице медиана
python run_all.py --only task2
```

## Структура

```
lab2/
├── common/
│   ├── config.py     настройки из .env
│   ├── schema.py     модель ParsedPage, импортируется из ЛР1
│   ├── storage.py    сохранение в БД: синхронное и асинхронное
│   ├── pages.py      разбор HTML
│   ├── urls.py       список ссылок и деление на равные части
│   └── bench.py      замер времени и единый формат вывода
├── task1/            core.py + три программы суммирования
├── task2/            core.py + три парсера
└── run_all.py        прогон всего и сравнительные таблицы
```
