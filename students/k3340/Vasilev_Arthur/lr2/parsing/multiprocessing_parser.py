import argparse
import multiprocessing as mp
from time import perf_counter

from parsing.common import DEFAULT_WORKERS, URLS, fetch_title, split_evenly
from parsing.storage import DEFAULT_OWNER_ID, save_page_title


def parse_and_save(url: str, owner_id: int = DEFAULT_OWNER_ID) -> dict[str, object]:
    title = fetch_title(url)
    task_id = save_page_title(url, title, "multiprocessing", owner_id)
    print(f"[multiprocessing] {url} -> task #{task_id}: {title}")
    return {"url": url, "title": title, "task_id": task_id}


def _worker(chunk: list[str], owner_id: int, queue: mp.Queue) -> None:
    for url in chunk:
        try:
            queue.put(parse_and_save(url, owner_id))
        except Exception as error:
            print(f"[multiprocessing] Ошибка для {url}: {error}")
            queue.put({"url": url, "error": str(error)})


def run(
    urls: list[str] = URLS,
    workers: int = DEFAULT_WORKERS,
    owner_id: int = DEFAULT_OWNER_ID,
) -> tuple[list[dict[str, object]], float]:
    chunks = split_evenly(urls, workers)
    queue: mp.Queue = mp.Queue()
    processes = [
        mp.Process(target=_worker, args=(chunk, owner_id, queue)) for chunk in chunks
    ]

    started = perf_counter()
    for process in processes:
        process.start()

    results = [queue.get() for _ in urls]
    for process in processes:
        process.join()
    elapsed = perf_counter() - started
    queue.close()
    return results, elapsed


def main() -> None:
    parser = argparse.ArgumentParser(description="Парсинг с использованием multiprocessing")
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--owner-id", type=int, default=DEFAULT_OWNER_ID)
    args = parser.parse_args()
    results, elapsed = run(workers=args.workers, owner_id=args.owner_id)
    successful = sum("task_id" in result for result in results)
    print(f"Успешно: {successful}/{len(results)}. Время: {elapsed:.3f} с")


if __name__ == "__main__":
    mp.freeze_support()
    main()
