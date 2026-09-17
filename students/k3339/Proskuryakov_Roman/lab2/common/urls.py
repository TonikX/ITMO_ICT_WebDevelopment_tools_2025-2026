from collections.abc import Sequence

URLS: tuple[str, ...] = (
    "https://en.wikipedia.org/wiki/Personal_finance",
    "https://en.wikipedia.org/wiki/Budget",
    "https://en.wikipedia.org/wiki/Compound_interest",
    "https://en.wikipedia.org/wiki/Financial_literacy",
    "https://ru.wikipedia.org/wiki/Личные_финансы",
    "https://www.cbr.ru/",
    "https://www.federalreserve.gov/",
    "https://www.ecb.europa.eu/home/html/index.en.html",
    "https://www.ecb.europa.eu/stats/html/index.en.html",
    "https://www.bankofengland.co.uk/",
    "https://www.bis.org/",
    "https://finance.yahoo.com/",
)


def split_evenly[T](items: Sequence[T], parts: int) -> list[list[T]]:
    if parts < 1:
        raise ValueError("parts must be >= 1")

    size, remainder = divmod(len(items), parts)
    chunks: list[list[T]] = []
    start = 0
    for index in range(parts):
        stop = start + size + (1 if index < remainder else 0)
        chunks.append(list(items[start:stop]))
        start = stop
    return chunks
