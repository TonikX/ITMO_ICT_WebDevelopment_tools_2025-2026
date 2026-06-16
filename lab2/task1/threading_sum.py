import os
import sys
import threading
import time

TOTAL = 10_000_000_000_000
WORKERS = os.cpu_count() or 4


def calculate_sum(start, end):
    total = 0
    for n in range(start, end + 1):
        total += n
    return total


def _worker(start, end, results, index):
    results[index] = calculate_sum(start, end)


def run(n, workers):
    chunk = n // workers
    results = [0] * workers
    threads = []
    for i in range(workers):
        start = i * chunk + 1
        end = n if i == workers - 1 else (i + 1) * chunk
        thread = threading.Thread(target=_worker, args=(start, end, results, i))
        threads.append(thread)
        thread.start()
    for thread in threads:
        thread.join()
    return sum(results)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else TOTAL
    started = time.perf_counter()
    result = run(n, WORKERS)
    elapsed = time.perf_counter() - started
    print(f"threading: sum(1..{n}) = {result}")
    print(f"workers={WORKERS} time={elapsed:.3f}s")
