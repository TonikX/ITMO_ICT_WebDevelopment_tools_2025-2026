## Лабораторная работа 2: Потоки. Процессы. Асинхронность.

Сравнение трёх моделей параллелизма в Python (threading / multiprocessing / async) на двух разных по природе задачах: CPU-bound (сумма ряда) и I/O-bound (HTTP-парсинг). Стек: Python 3.14, `httpx`, `beautifulsoup4`, `sqlite3`, `concurrent.futures.InterpreterPoolExecutor` (PEP 734).

## Задача 1. Различия между threading, multiprocessing и async

Считаем сумму чисел от 1 до 10⁸, разбивая диапазон на 8 воркеров. Сравниваем накладные расходы и реальный параллелизм трёх подходов.

_Threading — `threading.Thread` + общий список результатов_

```python
# lab2/task1_threading.py
def calculate_sum(start: int, end: int, results: list[int], idx: int) -> None:
    s = 0
    for i in range(start, end + 1):
        s += i
    results[idx] = s


def main() -> None:
    chunk = N // WORKERS
    threads: list[threading.Thread] = []
    results = [0] * WORKERS

    t0 = time.perf_counter()
    for i in range(WORKERS):
        start = i * chunk + 1
        end = N if i == WORKERS - 1 else (i + 1) * chunk
        t = threading.Thread(target=calculate_sum, args=(start, end, results, i))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    elapsed = time.perf_counter() - t0
```

_Multiprocessing — `mp.Pool.map`, каждый воркер живёт в отдельном процессе_

```python
# lab2/task1_multiprocessing.py
def calculate_sum(bounds: tuple[int, int]) -> int:
    start, end = bounds
    s = 0
    for i in range(start, end + 1):
        s += i
    return s


def main() -> None:
    chunk = N // WORKERS
    ranges = [
        (i * chunk + 1, N if i == WORKERS - 1 else (i + 1) * chunk)
        for i in range(WORKERS)
    ]

    t0 = time.perf_counter()
    with mp.Pool(WORKERS) as pool:
        results = pool.map(calculate_sum, ranges)
    elapsed = time.perf_counter() - t0
```

_Async — `asyncio.gather` поверх корутин в одном потоке_

```python
# lab2/task1_async.py
async def calculate_sum(start: int, end: int) -> int:
    s = 0
    for i in range(start, end + 1):
        s += i
    return s


async def main() -> None:
    chunk = N // WORKERS
    tasks = [
        asyncio.create_task(
            calculate_sum(i * chunk + 1, N if i == WORKERS - 1 else (i + 1) * chunk)
        )
        for i in range(WORKERS)
    ]
    t0 = time.perf_counter()
    results = await asyncio.gather(*tasks)
    elapsed = time.perf_counter() - t0
```

_Сравнение времени выполнения (N = 10⁸, 8 воркеров):_

| Подход          | Время  | Что происходит                                                  |
|-----------------|--------|-----------------------------------------------------------------|
| threading       | 1.346s | GIL сериализует CPU-bound потоки → нет ускорения                |
| multiprocessing | 0.370s | реальные ядра работают параллельно → ~3.6× быстрее              |
| async           | 1.442s | корутины внутри одного потока — без await'ов это последовательно |

**Вывод:** для CPU-bound в Python работает только `multiprocessing`. `threading` и `async` имеют смысл для I/O-bound задач, где задачи большую часть времени ждут ввод-вывода.

## Задача 2. Параллельный парсинг веб-страниц с сохранением в БД

Парсим 16 страниц с `books.toscrape.com`, для каждой берём `<h1>` и `.price_color`, складываем в SQLite. Список URL и инициализация схемы вынесены в общий модуль:

```python
# lab2/task2_db.py
def init_db() -> None:
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                price TEXT,
                url TEXT,
                approach TEXT
            )
        """)
```

_Threading — синхронный `httpx.get` в каждом потоке_

```python
# lab2/task2_threading.py
def parse_and_save(url: str) -> None:
    html = httpx.get(url, timeout=10).text
    soup = BeautifulSoup(html, "html.parser")
    title = soup.find("h1").get_text(strip=True)
    price_tag = soup.find("p", class_="price_color")
    price = price_tag.get_text(strip=True) if price_tag else None

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "INSERT INTO books(title, price, url, approach) VALUES (?, ?, ?, ?)",
            (title, price, url, "threading"),
        )


def main() -> None:
    init_db()
    threads = [threading.Thread(target=parse_and_save, args=(u,)) for u in URLS]
    for t in threads: t.start()
    for t in threads: t.join()
```

_Subinterpreters — `concurrent.futures.InterpreterPoolExecutor` (PEP 734, Python 3.14). Каждый воркер живёт в отдельном минимальном интерпретаторе со своим GIL_

```python
# lab2/task2_interpreters.py
from concurrent.futures import InterpreterPoolExecutor

def parse_and_save(url: str) -> str:
    import sqlite3
    import httpx
    from bs4 import BeautifulSoup

    html = httpx.get(url, timeout=10).text
    soup = BeautifulSoup(html, "html.parser")
    ...
    with sqlite3.connect("books.db", timeout=10) as conn:
        conn.execute(
            "INSERT INTO books(title, price, url, approach) VALUES (?, ?, ?, ?)",
            (title, price, url, "interpreters"),
        )


def main() -> None:
    init_db()
    with InterpreterPoolExecutor(max_workers=8) as ex:
        list(ex.map(parse_and_save, URLS))
```

_Async — один поток, `httpx.AsyncClient` + `asyncio.gather`. Соединение переиспользуется_

```python
# lab2/task2_async.py
async def parse_and_save(client: httpx.AsyncClient, url: str) -> None:
    resp = await client.get(url, timeout=10)
    soup = BeautifulSoup(resp.text, "html.parser")
    title = soup.find("h1").get_text(strip=True)
    ...

async def main() -> None:
    init_db()
    async with httpx.AsyncClient() as client:
        await asyncio.gather(*(parse_and_save(client, u) for u in URLS))
```

_Сравнение времени (16 страниц):_

| Подход          | Время   | Заметки                                                              |
|-----------------|---------|----------------------------------------------------------------------|
| async (httpx)   | 0.466s  | минимальные накладные расходы, переиспользование TCP-соединений     |
| threading       | 0.541s  | во время сетевого ожидания GIL отпускается                           |
| interpreters    | 0.991s  | каждый субинтерпретатор заново импортирует `httpx`/`bs4`             |

**Вывод:** на I/O-bound задачах ускоряют все три подхода (во время сетевого ожидания GIL отпускается или обходится). `async` чуть впереди за счёт меньшего overhead'а на переключение и переиспользования соединений в `ClientSession`. `interpreters` платит за импорт зависимостей в каждом субинтерпретаторе — их сила раскроется на CPU-bound (свой GIL у каждого), а не на сетевых запросах.

## Особенности subinterpreters в Python 3.14

InterpreterPoolExecutor требует, чтобы импорты в каждом субинтерпретаторе были **subinterpreter-safe**. Это работает не для всех C-расширений: например, `pydantic_core` явно отказывается грузиться (`ImportError: module pydantic_core._pydantic_core does not support loading in subinterpreters`). Поэтому в воркер-функции `parse_and_save` импорт логгера на pydantic-конфиге пропущен — используется обычный `print`. Для красивых логов в этой работе используется логгер из shared/logger (см. lab3), но он не тащится внутрь субинтерпретаторов.

## Файловая структура

```
lab2/
├── pyproject.toml             # uv: httpx, beautifulsoup4
├── task1_threading.py         # CPU-bound: 8 потоков
├── task1_multiprocessing.py   # CPU-bound: 8 процессов
├── task1_async.py             # CPU-bound: asyncio.gather
├── task2_db.py                # общая SQLite-схема + 16 URL
├── task2_threading.py         # I/O-bound: 16 потоков
├── task2_interpreters.py      # I/O-bound: 8 субинтерпретаторов (PEP 734)
├── task2_async.py             # I/O-bound: aiohttp.gather
└── shared/logger/             # цветной логгер (заимствован из tgex-backend)
```

## Запуск

```bash
cd lab2
uv run task1_threading.py
uv run task1_multiprocessing.py
uv run task1_async.py

uv run task2_threading.py
uv run task2_interpreters.py
uv run task2_async.py

sqlite3 books.db "SELECT approach, COUNT(*) FROM books GROUP BY approach;"
```

## Выводы

CPU-bound и I/O-bound задачи требуют разных моделей параллелизма. Из-за GIL `threading` и `asyncio` не дают ускорения на CPU-bound — единственный рабочий вариант это `multiprocessing` (или новые субинтерпретаторы, у каждого свой GIL). На I/O-bound выигрывает `async` за счёт минимальных накладных расходов и переиспользования соединений. Subinterpreters из Python 3.14 — перспективная альтернатива multiprocessing'у с более лёгким стартом и прямыми каналами обмена данными, но экосистема ещё догоняет (не все C-расширения совместимы).
