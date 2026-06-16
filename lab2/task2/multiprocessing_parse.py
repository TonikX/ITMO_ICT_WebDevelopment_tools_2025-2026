import re
import time
import urllib.request
from multiprocessing import Pool

from db import save_title

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
WORKERS = 4

URLS = [
    "https://example.com",
    "https://www.python.org",
    "https://docs.python.org/3/",
    "https://www.iana.org/help/example-domains",
    "https://en.wikipedia.org/wiki/Python_(programming_language)",
    "https://en.wikipedia.org/wiki/Thread_(computing)",
    "https://en.wikipedia.org/wiki/Process_(computing)",
    "https://en.wikipedia.org/wiki/Asynchronous_I/O",
]


def fetch_title(url):
    request = urllib.request.Request(url, headers={"User-Agent": "lab2/1.0"})
    with urllib.request.urlopen(request, timeout=15) as response:
        html = response.read().decode("utf-8", errors="replace")
    match = TITLE_RE.search(html)
    return match.group(1).strip() if match else "(no title)"


def parse_and_save(url):
    try:
        title = fetch_title(url)
    except Exception as exc:
        print(f"(error: {exc})  <-  {url}")
        return
    save_title(title)
    print(f"{title}  <-  {url}")


def chunks(items, n):
    size = max(1, (len(items) + n - 1) // n)
    return [items[i:i + size] for i in range(0, len(items), size)]


def worker(urls):
    for url in urls:
        parse_and_save(url)


def run():
    with Pool(WORKERS) as pool:
        pool.map(worker, chunks(URLS, WORKERS))


if __name__ == "__main__":
    started = time.perf_counter()
    run()
    print(f"multiprocessing: {len(URLS)} pages in {time.perf_counter() - started:.3f}s")
