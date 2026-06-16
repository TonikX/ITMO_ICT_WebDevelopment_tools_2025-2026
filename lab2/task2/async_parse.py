import asyncio
import re
import time
import urllib.request

from db import save_title_async

TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)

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


async def parse_and_save(url):
    try:
        title = await asyncio.to_thread(fetch_title, url)
    except Exception as exc:
        print(f"(error: {exc})  <-  {url}")
        return
    await save_title_async(title)
    print(f"{title}  <-  {url}")


async def run():
    await asyncio.gather(*(parse_and_save(url) for url in URLS))


if __name__ == "__main__":
    started = time.perf_counter()
    asyncio.run(run())
    print(f"async: {len(URLS)} pages in {time.perf_counter() - started:.3f}s")
