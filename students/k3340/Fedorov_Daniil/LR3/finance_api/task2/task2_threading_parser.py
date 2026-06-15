import threading
import time

import requests

from parser import (
    URLS,
    WORKERS,
    HEADERS,
    split_list,
    extract_title,
    save_page_sync,
)


APPROACH = "threading"


def parse_and_save(url: str) -> None:
    """
    Загружает страницу, достаёт title и сохраняет результат в БД.
    """
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        title = extract_title(response.text)
        save_page_sync(url, title, APPROACH)


    except Exception as error:
        print(f"[{APPROACH}] Ошибка при обработке {url}: {error}")


def worker(urls: list[str]) -> None:
    """
    Функция для одного потока.
    Поток получает свою часть URL и обрабатывает их по очереди.
    """
    for url in urls:
        parse_and_save(url)


def main() -> None:
    url_parts = split_list(URLS, WORKERS)
    threads = []

    start_time = time.perf_counter()

    for part in url_parts:
        thread = threading.Thread(target=worker, args=(part,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    end_time = time.perf_counter()
    duration = end_time - start_time

    print(f"Время выполнения threading: {duration:.4f} секунд")


if __name__ == "__main__":
    main()