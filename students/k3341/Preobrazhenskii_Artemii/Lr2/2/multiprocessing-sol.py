import multiprocessing as mp
import time

import psycopg2
from config import DATABASE_URL, URLS, USER_ID
from parser import load_html_sync


def parse_and_save(url: str):
    title = load_html_sync(url)
    connection = psycopg2.connect(DATABASE_URL)
    with connection.cursor() as cursor:
        cursor.execute(
            """
            insert into tasks (user_id, title)
            values (%s, %s)
            """,
            (USER_ID, title),
        )
    connection.commit()
    connection.close()
    print(url, "->", title)


def worker(part: list[str]):
    for url in part:
        parse_and_save(url)


if __name__ == "__main__":
    start = time.perf_counter()
    parts = [URLS[0:3], URLS[3:6], URLS[6:9]]
    with mp.Pool(3) as pool:
        pool.map(worker, parts)
    print("Time:", round(time.perf_counter() - start, 4))
