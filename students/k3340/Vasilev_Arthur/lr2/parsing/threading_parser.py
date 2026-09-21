import argparse
import threading
from time import perf_counter

from parsing.common import DEFAULT_WORKERS, URLS, fetch_title, split_evenly
from parsing.storage import DEFAULT_OWNER_ID, save_page_title


def parse_and_save(url: str, owner_id: int = DEFAULT_OWNER_ID) -> dict[str, object]:
    title = fetch_title(url)
    task_id = save_page_title(url, title, "threading", owner_id)
    print(f"[threading] {url} -> task #{task_id}: {title}")
    return {"url": url, "title": title, "task_id": task_id}


def run(
    urls: list[str] = URLS,
    workers: int = DEFAULT_WORKERS,
    owner_id: int = DEFAULT_OWNER_ID,
) -> tuple[list[dict[str, object]], float]:
    chunks = split_evenly(urls, workers)
    results: list[dict[str, object]] = []
    lock = threading.Lock()

    def worker(chunk: list[str]) -> None:
        for url in chunk:
            try:
                result = parse_and_save(url, owner_id)
            except Exception as error:
                result = {"url": url, "error": str(error)}
                print(f"[threading] Ошибка для {url}: {error}")
            with lock:
                results.append(result)

    started = perf_counter()
    threads = [threading.Thread(target=worker, args=(chunk,)) for chunk in chunks]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results, perf_counter() - started


def main() -> None:
    parser = argparse.ArgumentParser(description="Парсинг с использованием threading")
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--owner-id", type=int, default=DEFAULT_OWNER_ID)
    args = parser.parse_args()
    results, elapsed = run(workers=args.workers, owner_id=args.owner_id)
    successful = sum("task_id" in result for result in results)
    print(f"Успешно: {successful}/{len(results)}. Время: {elapsed:.3f} с")


if __name__ == "__main__":
    main()
