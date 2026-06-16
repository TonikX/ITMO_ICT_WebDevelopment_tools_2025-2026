from __future__ import annotations

import asyncio
import time


LIMIT = 10_000_000_000_000
WORKERS = 8


async def calculate_sum(start: int, end: int) -> int:
    await asyncio.sleep(0)
    return (start + end) * (end - start + 1) // 2


def split_range(limit: int, workers: int) -> list[tuple[int, int]]:
    chunk_size = limit // workers
    ranges = []

    for index in range(workers):
        start = index * chunk_size + 1
        end = limit if index == workers - 1 else (index + 1) * chunk_size
        ranges.append((start, end))

    return ranges


async def main() -> None:
    started_at = time.perf_counter()
    ranges = split_range(LIMIT, WORKERS)
    tasks = [asyncio.create_task(calculate_sum(start, end)) for start, end in ranges]
    parts = await asyncio.gather(*tasks)
    total = sum(parts)
    elapsed = time.perf_counter() - started_at

    print(f"Approach: async")
    print(f"Workers: {WORKERS}")
    print(f"Sum: {total}")
    print(f"Elapsed: {elapsed:.6f} seconds")


if __name__ == "__main__":
    asyncio.run(main())
