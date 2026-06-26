"""Задача 2: парсер на threading."""
import threading
import time

import requests

from common import extract_title, save_page
from urls import URLS

WORKERS = 4
TIMEOUT = 15


def parse_and_save(url: str) -> None:
    """Скачивает страницу, извлекает title, сохраняет в БД и печатает результат."""
    try:
        response = requests.get(url, timeout=TIMEOUT)
        title = extract_title(response.text)
        page_id = save_page(url, title)
        print(f"[threading] #{page_id} {url} -> {title}")
    except Exception as exc:  # noqa: BLE001
        print(f"[threading] ERROR {url}: {exc}")


def _worker(urls: list[str]) -> None:
    for url in urls:
        parse_and_save(url)


def run(urls: list[str] = URLS, workers: int = WORKERS) -> float:
    """Делит список URL между потоками и замеряет общее время."""
    chunks: list[list[str]] = [urls[i::workers] for i in range(workers)]
    threads = [threading.Thread(target=_worker, args=(chunk,)) for chunk in chunks]

    start_time = time.perf_counter()
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return time.perf_counter() - start_time


if __name__ == "__main__":
    elapsed = run()
    print(f"\n[threading] total time = {elapsed:.4f} s for {len(URLS)} urls")
