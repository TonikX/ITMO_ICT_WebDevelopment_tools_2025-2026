# ЛР 2. Потоки. Процессы. Асинхронность.

## Запуск

```bash
# Задача 1
python task1/threading_sum.py 100000000
python task1/multiprocessing_sum.py 100000000
python task1/async_sum.py 100000000

# Задача 2
python task2/threading_parse.py
python task2/multiprocessing_parse.py
python task2/async_parse.py
```

Задача 2 пишет в БД из ЛР1 (`travelmates_db`). Перед запуском: БД должна существовать и быть мигрирована (`alembic upgrade head` в
`lab1`), а в окружении должен стоять драйвер `psycopg2` (он есть в `lab1/.venv` — запускайте её интерпретатором, либо
`pip install psycopg2-binary`). Подключение и запись вынесены в общий модуль `task2/db.py` (его импортируют все три программы):
строка подключения захардкожена там — `DB_DSN = "postgresql://postgres:123@localhost:5432/web2-lr1"`.

## Задача 1. Сумма всех чисел от 1 до N

Каждая программа содержит `calculate_sum()`, бьёт диапазон `1 - N` на `WORKERS` равных кусков, считает их параллельно и складывает
частичные суммы.

- threading: на каждый кусок свой `threading.Thread`, результат пишется в общий список `results`, затем `join` и `sum`.
- multiprocessing: `Pool(WORKERS).map(calculate_sum, ranges)` - пул процессов считает куски параллельно на разных ядрах,
  возвращает частичные суммы
- async: `WORKERS` корутин через `asyncio.gather`

### Результаты

| Подход          | Время   |
| --------------- | ------- |
| threading       | 1.98 с  |
| async           | 1.99 с  |
| multiprocessing | 0.392 с |

## Задача 2. Параллельный парсинг заголовков веб-страниц

### Результаты

| Подход          | Время    |
| --------------- | -------- |
| threading       | 1.540 с  |
| async           | 0.993 с  |
| multiprocessing | 15.965 с |

## Выводы

1. GIL делает `threading` бесполезным для CPU-bound задач — параллелизма вычислений нет.
2. multiprocessing - единственный способ задействовать несколько ядер для счёта (в нашем тесте ×5), ценой накладных расходов на
   процессы.
3. asyncio не ускоряет вычисления вообще (один поток)
4. Критерий выбора: CPU-bound - процессы; I/O-bound - потоки или async
