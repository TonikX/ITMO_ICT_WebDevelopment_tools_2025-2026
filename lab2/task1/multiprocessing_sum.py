import os
import sys
import time
from multiprocessing import Pool

TOTAL = 10_000_000_000_000
WORKERS = os.cpu_count() or 4


def calculate_sum(bounds):
    start, end = bounds
    total = 0
    for n in range(start, end + 1):
        total += n
    return total


def split(n, workers):
    chunk = n // workers
    ranges = []
    for i in range(workers):
        start = i * chunk + 1
        end = n if i == workers - 1 else (i + 1) * chunk
        ranges.append((start, end))
    return ranges


def run(n, workers):
    with Pool(workers) as pool:
        parts = pool.map(calculate_sum, split(n, workers))
    return sum(parts)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else TOTAL
    started = time.perf_counter()
    result = run(n, WORKERS)
    elapsed = time.perf_counter() - started
    print(f"multiprocessing: sum(1..{n}) = {result}")
    print(f"workers={WORKERS} time={elapsed:.3f}s")
