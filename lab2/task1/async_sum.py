import asyncio
import os
import sys
import time

TOTAL = 10_000_000_000_000
WORKERS = os.cpu_count() or 4


async def calculate_sum(start, end):
    total = 0
    for n in range(start, end + 1):
        total += n
    return total


async def run(n, workers):
    chunk = n // workers
    tasks = []
    for i in range(workers):
        start = i * chunk + 1
        end = n if i == workers - 1 else (i + 1) * chunk
        tasks.append(asyncio.create_task(calculate_sum(start, end)))
    parts = await asyncio.gather(*tasks)
    return sum(parts)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else TOTAL
    started = time.perf_counter()
    result = asyncio.run(run(n, WORKERS))
    elapsed = time.perf_counter() - started
    print(f"async: sum(1..{n}) = {result}")
    print(f"workers={WORKERS} time={elapsed:.3f}s")
