import asyncpg
import psycopg2

DB_DSN = "postgresql://postgres:123@localhost:5432/web2-lr1"


def save_title(title):
    con = psycopg2.connect(DB_DSN)
    try:
        with con, con.cursor() as cur:
            cur.execute(
                "INSERT INTO tag (name) VALUES (%s) ON CONFLICT (name) DO NOTHING",
                (title,),
            )
    finally:
        con.close()


async def save_title_async(title):
    con = await asyncpg.connect(DB_DSN)
    try:
        await con.execute(
            "INSERT INTO tag (name) VALUES ($1) ON CONFLICT (name) DO NOTHING",
            title,
        )
    finally:
        await con.close()
