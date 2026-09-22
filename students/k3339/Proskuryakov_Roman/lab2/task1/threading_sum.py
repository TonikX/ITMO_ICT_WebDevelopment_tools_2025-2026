import threading

from common.bench import Timer

from .core import calculate_sum, parse_args, report_sum, split_range


def worker(start: int, end: int, results: list[int], index: int) -> None:
    results[index] = calculate_sum(start, end)


def main() -> None:
    args = parse_args("Сумма 1..N в несколько потоков")

    ranges = split_range(args.n, args.workers)
    results = [0] * args.workers
    threads = [
        threading.Thread(target=worker, args=(start, end, results, index), name=f"sum-{index}")
        for index, (start, end) in enumerate(ranges)
    ]

    with Timer() as timer:
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        total = sum(results)

    report_sum("Задача 1 · threading", args.n, args.workers, total, timer.elapsed)


if __name__ == "__main__":
    main()
