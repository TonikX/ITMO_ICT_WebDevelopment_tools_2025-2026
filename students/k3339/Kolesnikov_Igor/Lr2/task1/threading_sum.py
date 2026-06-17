"""Задача 1: вычисление суммы чисел диапазона с помощью threading."""
import threading
import time

START = 1
END = 100_000_000
WORKERS = 4


def _partial_sum(start: int, end: int, results: list[int], index: int) -> None:
    """Суммирует числа [start, end) перебором (без формулы)."""
    total = 0
    for number in range(start, end):
        total += number
    results[index] = total


def calculate_sum(start: int = START, end: int = END, workers: int = WORKERS) -> int:
    """Разбивает диапазон на части и считает сумму в нескольких потоках."""
    end_exclusive = end + 1
    chunk = (end_exclusive - start) // workers
    threads: list[threading.Thread] = []
    results = [0] * workers

    for i in range(workers):
        chunk_start = start + i * chunk
        chunk_end = end_exclusive if i == workers - 1 else chunk_start + chunk
        thread = threading.Thread(
            target=_partial_sum, args=(chunk_start, chunk_end, results, i)
        )
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    return sum(results)


def run() -> tuple[int, float]:
    start_time = time.perf_counter()
    result = calculate_sum()
    elapsed = time.perf_counter() - start_time
    return result, elapsed


if __name__ == "__main__":
    result, elapsed = run()
    print(f"[threading] sum({START}..{END}) = {result}")
    print(f"[threading] time = {elapsed:.4f} s")
