import argparse
import threading
import time


DEFAULT_LIMIT = 100_000_000
DEFAULT_WORKERS = 8


def calculate_sum(start: int, end: int) -> int:
    total = 0

    for number in range(start, end + 1):
        total += number

    return total


def split_range(limit: int, parts: int) -> list[tuple[int, int]]:
    chunk_size = limit // parts
    ranges = []
    start = 1

    for index in range(parts):
        end = limit if index == parts - 1 else start + chunk_size - 1
        ranges.append((start, end))
        start = end + 1

    return ranges


def worker(index: int, start: int, end: int, results: list[int]) -> None:
    results[index] = calculate_sum(start, end)


def main() -> None:
    parser = argparse.ArgumentParser(description="Sum numbers with threading")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = parser.parse_args()

    started_at = time.perf_counter()
    ranges = split_range(args.limit, args.workers)
    results = [0] * len(ranges)
    threads = []

    for index, (start, end) in enumerate(ranges):
        thread = threading.Thread(target=worker, args=(index, start, end, results))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    total = sum(results)
    elapsed = time.perf_counter() - started_at

    print(f"sum={total}")
    print(f"workers={args.workers}")
    print(f"elapsed={elapsed:.6f}s")


if __name__ == "__main__":
    main()
