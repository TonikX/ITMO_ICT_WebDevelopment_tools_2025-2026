import argparse
import multiprocessing
import time


DEFAULT_LIMIT = 100_000_000
DEFAULT_WORKERS = multiprocessing.cpu_count()


def calculate_sum(bounds: tuple[int, int]) -> int:
    start, end = bounds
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Sum numbers with multiprocessing")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = parser.parse_args()

    started_at = time.perf_counter()
    ranges = split_range(args.limit, args.workers)

    with multiprocessing.Pool(processes=args.workers) as pool:
        total = sum(pool.map(calculate_sum, ranges))

    elapsed = time.perf_counter() - started_at

    print(f"sum={total}")
    print(f"workers={args.workers}")
    print(f"elapsed={elapsed:.6f}s")


if __name__ == "__main__":
    main()
