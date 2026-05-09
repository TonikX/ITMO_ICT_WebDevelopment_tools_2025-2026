import argparse
import asyncio
import time


DEFAULT_LIMIT = 100_000_000
DEFAULT_WORKERS = 8
YIELD_EVERY = 100_000


async def calculate_sum(start: int, end: int) -> int:
    total = 0

    for index, number in enumerate(range(start, end + 1), start=1):
        total += number

        if index % YIELD_EVERY == 0:
            await asyncio.sleep(0)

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


async def run(limit: int, workers: int) -> tuple[int, float]:
    started_at = time.perf_counter()
    ranges = split_range(limit, workers)
    tasks = [calculate_sum(start, end) for start, end in ranges]
    partial_sums = await asyncio.gather(*tasks)
    elapsed = time.perf_counter() - started_at
    return sum(partial_sums), elapsed


def main() -> None:
    parser = argparse.ArgumentParser(description="Sum numbers with asyncio")
    parser.add_argument("--limit", type=int, default=DEFAULT_LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    args = parser.parse_args()

    total, elapsed = asyncio.run(run(args.limit, args.workers))

    print(f"sum={total}")
    print(f"workers={args.workers}")
    print(f"elapsed={elapsed:.6f}s")


if __name__ == "__main__":
    main()
