"""Задача 2: парсер на multiprocessing."""
import multiprocessing
import time

import requests

from common import extract_title, save_page
from database.connection import engine
from urls import URLS

WORKERS = 4
TIMEOUT = 15


def parse_and_save(url: str) -> None:
    """Скачивает страницу, извлекает title, сохраняет в БД и печатает результат."""
    try:
        response = requests.get(url, timeout=TIMEOUT)
        title = extract_title(response.text)
        page_id = save_page(url, title)
        print(f"[multiprocessing] #{page_id} {url} -> {title}")
    except Exception as exc:  # noqa: BLE001
        print(f"[multiprocessing] ERROR {url}: {exc}")


def _worker(urls: list[str]) -> None:
    # Соединения нельзя наследовать после fork — обновляем пул в дочернем процессе.
    engine.dispose()
    for url in urls:
        parse_and_save(url)


def run(urls: list[str] = URLS, workers: int = WORKERS) -> float:
    """Делит список URL между процессами и замеряет общее время."""
    chunks: list[list[str]] = [urls[i::workers] for i in range(workers)]
    processes = [
        multiprocessing.Process(target=_worker, args=(chunk,)) for chunk in chunks
    ]

    start_time = time.perf_counter()
    for process in processes:
        process.start()
    for process in processes:
        process.join()
    return time.perf_counter() - start_time


if __name__ == "__main__":
    elapsed = run()
    print(f"\n[multiprocessing] total time = {elapsed:.4f} s for {len(URLS)} urls")
