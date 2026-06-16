from time import perf_counter
from threading import Thread

LIMIT = 10_000_000_000_000
WORKERS = 8


def calculate_sum(start: int, end: int) -> int:
    return (start + end) * (end - start + 1) // 2


def split_ranges(limit: int, parts: int) -> list[tuple[int, int]]:
    step = limit // parts
    ranges = []
    current = 1
    for index in range(parts):
        end = limit if index == parts - 1 else current + step - 1
        ranges.append((current, end))
        current = end + 1
    return ranges


def main() -> None:
    started_at = perf_counter()
    results = [0] * WORKERS
    threads = []
    for index, (start, end) in enumerate(split_ranges(LIMIT, WORKERS)):
        thread = Thread(target=lambda i, s, e: results.__setitem__(i, calculate_sum(s, e)), args=(index, start, end))
        thread.start()
        threads.append(thread)
    for thread in threads:
        thread.join()
    print({"approach": "threading", "sum": sum(results), "seconds": round(perf_counter() - started_at, 6)})


if __name__ == "__main__":
    main()
