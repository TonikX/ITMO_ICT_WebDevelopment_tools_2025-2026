from __future__ import annotations

DEFAULT_URLS = [
    "https://example.com/",
    "https://www.python.org/",
    "https://docs.python.org/3/library/asyncio.html",
    "https://fastapi.tiangolo.com/",
    "https://www.postgresql.org/",
    "https://www.sqlalchemy.org/",
]


def split_urls(urls: list[str], workers: int) -> list[list[str]]:
    if workers < 1:
        raise ValueError("workers must be greater than zero")
    if not urls:
        raise ValueError("urls must not be empty")

    workers = min(workers, len(urls))
    chunks: list[list[str]] = [[] for _ in range(workers)]
    for index, url in enumerate(urls):
        chunks[index % workers].append(url)
    return [chunk for chunk in chunks if chunk]
