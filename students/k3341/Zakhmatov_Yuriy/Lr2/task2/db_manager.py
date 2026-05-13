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
