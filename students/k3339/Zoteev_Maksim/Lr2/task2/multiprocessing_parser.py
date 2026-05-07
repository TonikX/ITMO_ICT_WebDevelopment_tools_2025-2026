import argparse
import multiprocessing
import time
from urllib.request import Request, urlopen

from common import DEFAULT_URLS, extract_title, init_db, save_title


def fetch_html(url: str) -> str:
    request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=20) as response:
        return response.read().decode("utf-8", errors="replace")


def parse_and_save(url: str) -> tuple[str, str]:
    html = fetch_html(url)
    title = extract_title(html)
    save_title(url, title)
    print(f"{url} -> {title}")
    return url, title


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse pages with multiprocessing")
    parser.add_argument("urls", nargs="*", default=DEFAULT_URLS)
    parser.add_argument("--workers", type=int, default=3)
    args = parser.parse_args()

    init_db()
    started_at = time.perf_counter()

    with multiprocessing.Pool(processes=args.workers) as pool:
        pool.map(parse_and_save, args.urls)

    elapsed = time.perf_counter() - started_at
    print(f"elapsed={elapsed:.6f}s")


if __name__ == "__main__":
    main()
