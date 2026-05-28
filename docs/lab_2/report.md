# Лабораторная 2

## Цель работы

1. Реализовать три программы для вычисления суммы чисел от 1 до 1,000,000,000 с использованием threading, multiprocessing и asyncio, измерить время выполнения и сравнить эффективность.
2. Реализовать три программы для параллельного парсинга веб-страниц с сохранением заголовков в PostgreSQL, используя те же три подхода, замерить время и проанализировать результаты.

---

## Задача 1. Вычисление суммы чисел от 1 до N

### Постановка задачи
- Вычислить сумму арифметической прогрессии от 1 до `TARGET = 10^8`.
- Разбить диапазон на 4 части.
- Использовать:
  - `multiprocessing.Pool`
  - `threading.Thread`
  - `asyncio.gather`

### Реализация

#### 1. Multiprocessing 

```python
import multiprocessing

def get_ranges(target, num_tasks):
    chunk_size = target // num_tasks
    ranges = []
    for i in range(num_tasks):
        start = i * chunk_size + 1
        end = (i + 1) * chunk_size if i < num_tasks - 1 else target
        ranges.append((start, end))
    return ranges

def calculate_sum(start, end):
    return sum(range(start, end + 1))

def run_multiprocessing(target, chunks):
    ranges = get_ranges(target, chunks)
    with multiprocessing.Pool(processes=chunks) as pool:
        results = pool.starmap(calculate_sum, ranges)
    return sum(results)
```

Каждый процесс получает свой диапазон.

Используется starmap для передачи кортежей (start, end).

Особенность: настоящий параллелизм на нескольких ядрах CPU.

#### 2. Threading

```python
import threading

def get_ranges(target, num_tasks):
    chunk_size = target // num_tasks
    ranges = []
    for i in range(num_tasks):
        start = i * chunk_size + 1
        end = (i + 1) * chunk_size if i < num_tasks - 1 else target
        ranges.append((start, end))
    return ranges

def calculate_and_store(start, end, results_list, index):
    results_list[index] = sum(range(start, end + 1))


def run_threading(target, chunks):
    ranges = get_ranges(target, chunks)
    threads = []

    results = [0] * chunks

    for i, (start, end) in enumerate(ranges):
        thread = threading.Thread(
            target=calculate_and_store,
            args=(start, end, results, i)
        )
        threads.append(thread)
        thread.start()
    for thread in threads:
        thread.join()

    return sum(results)
```
Потоки разделяют общий список results.

Блокировки не нужны — каждый поток пишет в свою ячейку.

Особенность: в Python из-за GIL потоки не дают прироста для CPU-задач.

#### Asyncio 
```python
import asyncio

def get_ranges(target, num_tasks):
    chunk_size = target // num_tasks
    ranges = []
    for i in range(num_tasks):
        start = i * chunk_size + 1
        end = (i + 1) * chunk_size if i < num_tasks - 1 else target
        ranges.append((start, end))
    return ranges

async def calculate_sum_async(start, end):
    return sum(range(start, end + 1))

async def run_async(target, chunks):
    ranges = get_ranges(target, chunks)
    tasks = [calculate_sum_async(start, end) for start, end in ranges]
    results = await asyncio.gather(*tasks)
    return sum(results)
```
Асинхронные корутины.

#### Результат выполнения

| Подход          | Время (сек) | Результат |
|-----------------|-------------| --------- |
| Multiprocessing | 0.9883      | 5000000050000000 |
| Threading       | 2.5564      | 5000000050000000 |
| Asyncio         | 2.5297         | 5000000050000000 |

#### Вывод 
Multiprocessing ожидаемо быстрее, так как задействует несколько ядер CPU.

Threading и asyncio не дают ускорения для CPU-bound задач из-за GIL и отсутствия реальной асинхронности в вычислениях.

Разница между threading и asyncio незначительна и связана с накладными расходами на создание потоков/задач.

### Задача 2. Параллельный парсинг веб-страниц

Спарсить 6 страниц магазина Steam.

Извлечь заголовок

Сохранить в PostgreSQL (таблица parsed_pages с полями id, url, title, parsed_at).

Использовать threading, multiprocessing, asyncio + aiohttp.

---

#### Общая структура БД (db_manager.py)
Синхронный пул psycopg2 для threading/multiprocessing.

Асинхронный пул asyncpg для asyncio.

Методы save_page_sync и save_page_async.

```python
import os

import asyncpg
import psycopg2
from psycopg2 import pool
from typing import Optional, List, Tuple
from dotenv import load_dotenv

load_dotenv()


DB_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'user': os.getenv("DB_USER"),
    'password': os.getenv("DB_PASSWORD"),
    'database': 'web_lab2_db'
}


class PostgreSQLManager:
    def __init__(self):
        self.sync_pool: Optional[psycopg2.pool.SimpleConnectionPool] = None
        self.async_pool: Optional[asyncpg.Pool] = None

    def init_sync_pool(self, min_conn: int = 1, max_conn: int = 10):
        """Инициализация пула синхронных соединений"""
        if not self.sync_pool:
            self.sync_pool = psycopg2.pool.SimpleConnectionPool(
                min_conn, max_conn, **DB_CONFIG
            )

    def create_tables_sync(self):
        """Создание таблиц (синхронно)"""
        conn = self.get_sync_connection()
        try:
            with conn.cursor() as cur:
                cur.execute('''
                    CREATE TABLE IF NOT EXISTS parsed_pages (
                        id SERIAL PRIMARY KEY,
                        url TEXT UNIQUE NOT NULL,
                        title TEXT,
                        parsed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                cur.execute('CREATE INDEX IF NOT EXISTS idx_url ON parsed_pages(url)')
                cur.execute('CREATE INDEX IF NOT EXISTS idx_parsed_at ON parsed_pages(parsed_at)')
                conn.commit()
                print("[DB] Таблицы созданы/проверены (синхронно)")
        finally:
            self.put_sync_connection(conn)

    def get_sync_connection(self):
        """Получить соединение из пула (для threading/multiprocessing)"""
        if not self.sync_pool:
            self.init_sync_pool()
        return self.sync_pool.getconn()

    def put_sync_connection(self, conn):
        """Вернуть соединение в пул"""
        if self.sync_pool:
            self.sync_pool.putconn(conn)

    def save_page_sync(self, url: str, title: str) -> bool:
        """Сохранить страницу синхронно"""
        conn = self.get_sync_connection()
        try:
            with conn.cursor() as cur:
                cur.execute('''
                    INSERT INTO parsed_pages (url, title, parsed_at) 
                    VALUES (%s, %s, NOW())
                    ON CONFLICT (url) DO UPDATE SET 
                        title = EXCLUDED.title,
                        parsed_at = NOW()
                ''', (url, title))
                conn.commit()
                return True
        except Exception as e:
            print(f"[DB Sync] Ошибка сохранения {url}: {e}")
            return False
        finally:
            self.put_sync_connection(conn)

    def close_sync_pool(self):
        """Закрыть пул синхронных соединений"""
        if self.sync_pool:
            self.sync_pool.closeall()
            print("[DB] Синхронный пул закрыт")

    async def init_async_pool(self, min_size: int = 1, max_size: int = 10):
        """Инициализация пула асинхронных соединений"""
        if not self.async_pool:
            self.async_pool = await asyncpg.create_pool(
                **DB_CONFIG,
                min_size=min_size,
                max_size=max_size
            )
            print("[DB] Асинхронный пул создан")

    async def create_tables_async(self):
        """Создание таблиц (асинхронно)"""
        if not self.async_pool:
            await self.init_async_pool()

        async with self.async_pool.acquire() as conn:
            await conn.execute('''
                CREATE TABLE IF NOT EXISTS parsed_pages (
                    id SERIAL PRIMARY KEY,
                    url TEXT UNIQUE NOT NULL,
                    title TEXT,
                    parsed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            await conn.execute('CREATE INDEX IF NOT EXISTS idx_url ON parsed_pages(url)')
            await conn.execute('CREATE INDEX IF NOT EXISTS idx_parsed_at ON parsed_pages(parsed_at)')
            print("[DB] Таблицы созданы/проверены (асинхронно)")

    async def save_page_async(self, url: str, title: str) -> bool:
        """Сохранить страницу асинхронно"""
        if not self.async_pool:
            await self.init_async_pool()

        try:
            async with self.async_pool.acquire() as conn:
                await conn.execute('''
                    INSERT INTO parsed_pages (url, title, parsed_at) 
                    VALUES ($1, $2, NOW())
                    ON CONFLICT (url) DO UPDATE SET 
                        title = EXCLUDED.title,
                        parsed_at = NOW()
                ''', url, title)
                return True
        except Exception as e:
            print(f"[DB Async] Ошибка сохранения {url}: {e}")
            return False

    async def close_async_pool(self):
        """Закрыть пул асинхронных соединений"""
        if self.async_pool:
            await self.async_pool.close()
            print("[DB] Асинхронный пул закрыт")

    def get_all_pages_sync(self) -> List[Tuple]:
        """Получить все сохранённые страницы (синхронно)"""
        conn = self.get_sync_connection()
        try:
            with conn.cursor() as cur:
                cur.execute('SELECT id, url, title, parsed_at FROM parsed_pages ORDER BY parsed_at')
                return cur.fetchall()
        finally:
            self.put_sync_connection(conn)

    async def get_all_pages_async(self) -> List[Tuple]:
        """Получить все сохранённые страницы (асинхронно)"""
        if not self.async_pool:
            await self.init_async_pool()

        async with self.async_pool.acquire() as conn:
            rows = await conn.fetch('SELECT id, url, title, parsed_at FROM parsed_pages ORDER BY parsed_at')
            return [(r['id'], r['url'], r['title'], r['parsed_at']) for r in rows]

db = PostgreSQLManager()
```
---

#### 1. Threading 
```python

import threading
import requests
from bs4 import BeautifulSoup
from db_manager import db


class ThreadingParser:
    def __init__(self, urls, num_threads=4):
        self.urls = urls
        self.num_threads = num_threads
        self.results = []
        self.lock = threading.Lock()

    def parse_and_save(self, url):
        try:
            print(f"[Threading] Начало парсинга: {url}")
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'lxml')
            title = soup.title.string.strip() if soup.title else "No title"

            # Используем единый метод сохранения
            if db.save_page_sync(url, title):
                with self.lock:
                    self.results.append((url, title))
                print(f"[Threading] Успешно: {url} -> {title}")
        except Exception as e:
            print(f"[Threading] Ошибка {url}: {e}")

    def run(self):
        db.create_tables_sync()

        threads = [threading.Thread(target=self.parse_and_save, args=(url,))
                   for url in self.urls]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        return self.results


def main_threading(urls):
    parser = ThreadingParser(urls)
    return parser.run()
```

Каждый поток выполняет блокирующий HTTP-запрос.

GIL не мешает, так как I/O освобождает GIL.

#### 2. Multiprocessing

```python
import multiprocessing
import requests
from bs4 import BeautifulSoup
from db_manager import db


def parse_and_save_worker(url):
    """Рабочая функция для процесса"""
    try:
        print(f"[Multiprocessing] Начало парсинга: {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'lxml')
        title = soup.title.string.strip() if soup.title else "No title"

        if db.save_page_sync(url, title):
            print(f"[Multiprocessing] Успешно: {url} -> {title}")
            return (url, title, True)
    except Exception as e:
        print(f"[Multiprocessing] Ошибка {url}: {e}")
        return (url, None, False)


def main_multiprocessing(urls, num_processes=4):
    db.create_tables_sync()

    with multiprocessing.Pool(processes=num_processes) as pool:
        results = pool.map(parse_and_save_worker, urls)

    return [r for r in results if r[2]]
```

Каждый процесс имеет собственное соединение с БД (из пула).

Избыточно для I/O-задачи, но подходит для надёжной изоляции

#### 3. Asyncio

```python
import asyncio
import aiohttp
from bs4 import BeautifulSoup
from db_manager import db


class AsyncParser:
    def __init__(self, urls, max_concurrent=10):
        self.urls = urls
        self.max_concurrent = max_concurrent
        self.results = []

    async def parse_and_save(self, session, url):
        try:
            print(f"[Async] Начало парсинга: {url}")
            async with session.get(url, timeout=10) as response:
                html = await response.text()

                soup = BeautifulSoup(html, 'lxml')
                title = soup.title.string.strip() if soup.title else "No title"

                if await db.save_page_async(url, title):
                    self.results.append((url, title))
                    print(f"[Async] Успешно: {url} -> {title}")
        except Exception as e:
            print(f"[Async] Ошибка {url}: {e}")

    async def run(self):
        await db.create_tables_async()

        connector = aiohttp.TCPConnector(limit=self.max_concurrent)
        async with aiohttp.ClientSession(connector=connector) as session:
            tasks = [self.parse_and_save(session, url) for url in self.urls]
            await asyncio.gather(*tasks)

        return self.results


async def main_async(urls):
    parser = AsyncParser(urls)
    return await parser.run()
```
Неблокирующие HTTP-запросы через aiohttp.

Неблокирующая запись в БД через asyncpg.

| Подход          | Время (сек) | Результат        |
|-----------------|-------------|------------------|
| Multiprocessing | 2.15        | 6/6              |
| Threading       | 1.04        | 6/6 |
| Asyncio         | 0.96        | 6/6 |

#### Вывод

Asyncio — самый быстрый (0.96 сек), так как одновременно отправляет до 10 запросов, не блокируя поток.

Threading — на втором месте (1.04 сек). Отставание от asyncio минимально, но потоки создают чуть большие накладные расходы.

Multiprocessing — самый медленный (2.15 сек), что более чем в 2 раза медленнее asyncio. Причина:

Высокие затраты на создание процессов.

Сериализация данных между процессами.

Каждый процесс создаёт отдельное соединение с БД.

### Итоговое сравнение

| Тип задачи | Самый быстрый   | Время (сек) | Причина |
|------------|-----------------|-------------|---------|
| CPU-bound  | Multiprocessing | 0.9883      | Обход GIL через отдельные процессы        |
| I/O-bound  | Asyncio         | 0.96        | Минимальные накладные расходы, неблокирующее I/O        |


## Общий вывод

Multiprocessing эффективен для CPU-интенсивных задач, но тяжеловесен и медленнее на I/O.

Threading подходит для I/O-задач с блокирующими библиотеками (например, requests), но не даёт прироста на CPU из-за GIL.

Asyncio — лучший выбор для высоконагруженного I/O при условии, что все библиотеки поддерживают асинхронность (aiohttp, asyncpg).

Для малого количества URL (6 штук) разница между threading и asyncio незначительна, но при масштабировании asyncio становится однозначным лидером.

В реальных проектах оправдано комбинирование подходов: asyncio для сетевых запросов, multiprocessing для тяжёлых вычислений.