import threading

from common.bench import Timer
from common.pages import PageData, PageError
from common.urls import URLS, split_evenly

from .core import parse_args, parse_chunk, report_parse


def main() -> None:
    args = parse_args("Параллельный парсинг страниц в потоках")

    chunks = split_evenly(URLS, args.workers)
    collected: list[list[PageData | PageError]] = [[] for _ in chunks]

    def worker(index: int, urls: list[str]) -> None:
        collected[index] = parse_chunk(urls)

    threads = [
        threading.Thread(target=worker, args=(index, urls), name=f"parser-{index}")
        for index, urls in enumerate(chunks)
    ]

    print(f"Парсим {len(URLS)} ссылок в {len(threads)} потоках...")

    with Timer() as timer:
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()

    results = [item for chunk in collected for item in chunk]
    report_parse("Задача 2 · threading", args.workers, results, timer.elapsed)


if __name__ == "__main__":
    main()
