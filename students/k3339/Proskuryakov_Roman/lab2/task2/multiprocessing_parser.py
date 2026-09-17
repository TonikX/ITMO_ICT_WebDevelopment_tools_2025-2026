from multiprocessing import Pool

from common.bench import Timer
from common.urls import URLS, split_evenly

from .core import parse_args, parse_chunk, report_parse


def main() -> None:
    args = parse_args("Параллельный парсинг страниц в процессах")

    chunks = split_evenly(URLS, args.workers)
    print(f"Парсим {len(URLS)} ссылок в {len(chunks)} процессах...")

    with Timer() as timer:
        with Pool(processes=args.workers) as pool:
            collected = pool.map(parse_chunk, chunks)

    results = [item for chunk in collected for item in chunk]
    report_parse("Задача 2 · multiprocessing", args.workers, results, timer.elapsed)


if __name__ == "__main__":
    main()
