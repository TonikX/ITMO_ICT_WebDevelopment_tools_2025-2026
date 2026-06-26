"""Задача 1: вычисление суммы чисел диапазона с помощью asyncio."""
import asyncio
import time

START = 1
END = 100_000_000
WORKERS = 4


async def _partial_sum(start: int, end: int) -> int:
    """Суммирует числа [start, end) перебором (без формулы)."""
    total = 0
    for number in range(start, end):
        total += number
    return total


async def calculate_sum(
    start: int = START, end: int = END, workers: int = WORKERS
) -> int:
    """Разбивает диапазон на части и считает сумму набором корутин."""
    end_exclusive = end + 1
    chunk = (end_exclusive - start) // workers
    tasks = []

    for i in range(workers):
        chunk_start = start + i * chunk
        chunk_end = end_exclusive if i == workers - 1 else chunk_start + chunk
        tasks.append(_partial_sum(chunk_start, chunk_end))

    parts = await asyncio.gather(*tasks)
    return sum(parts)


def run() -> tuple[int, float]:
    start_time = time.perf_counter()
    result = asyncio.run(calculate_sum())
    elapsed = time.perf_counter() - start_time
    return result, elapsed


if __name__ == "__main__":
    result, elapsed = run()
    print(f"[asyncio] sum({START}..{END}) = {result}")
    print(f"[asyncio] time = {elapsed:.4f} s")
