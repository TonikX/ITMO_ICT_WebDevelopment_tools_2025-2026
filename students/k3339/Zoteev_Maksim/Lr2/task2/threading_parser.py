import argparse
import threading
import time
from urllib.request import Request, urlopen

from common import DEFAULT_URLS, extract_title, init_db, save_title


def fetch_html(url: str) -> str:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8", errors="replace")


def parse_and_save(url: str) -> tuple[str, str, float]:
    html = fetch_html(url)
    title = extract_title(html)
    db_elapsed = save_title(url, title)
    print(f"{url} -> {title}")
    return url, title, db_elapsed


def worker(urls: list[str], db_times: list[float], lock: threading.Lock) -> None:
    for url in urls:
        _, _, db_elapsed = parse_and_save(url)
        with lock:
            db_times.append(db_elapsed)


def split_urls(urls: list[str], workers: int) -> list[list[str]]:
    return [urls[index::workers] for index in range(workers)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse pages with threading")
    parser.add_argument("urls", nargs="*", default=DEFAULT_URLS)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()

    init_db()
    started_at = time.perf_counter()
    threads = []
    db_times = []
    lock = threading.Lock()

    for chunk in split_urls(args.urls, args.workers):
        thread = threading.Thread(target=worker, args=(chunk, db_times, lock))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    elapsed = time.perf_counter() - started_at
    print(f"db_elapsed={sum(db_times):.6f}s")
    print(f"elapsed={elapsed:.6f}s")


if __name__ == "__main__":
    main()
