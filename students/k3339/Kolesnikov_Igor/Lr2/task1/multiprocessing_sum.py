"""Задача 1: вычисление суммы чисел диапазона с помощью multiprocessing."""
import multiprocessing
import time

START = 1
END = 100_000_000
WORKERS = 4


def _partial_sum(start: int, end: int, queue: multiprocessing.Queue) -> None:
    """Суммирует числа [start, end) перебором (без формулы)."""
    total = 0
    for number in range(start, end):
        total += number
    queue.put(total)


def calculate_sum(start: int = START, end: int = END, workers: int = WORKERS) -> int:
    """Разбивает диапазон на части и считает сумму в нескольких процессах."""
    end_exclusive = end + 1
    chunk = (end_exclusive - start) // workers
    queue: multiprocessing.Queue = multiprocessing.Queue()
    processes: list[multiprocessing.Process] = []

    for i in range(workers):
        chunk_start = start + i * chunk
        chunk_end = end_exclusive if i == workers - 1 else chunk_start + chunk
        process = multiprocessing.Process(
            target=_partial_sum, args=(chunk_start, chunk_end, queue)
        )
        processes.append(process)
        process.start()

    total = sum(queue.get() for _ in range(workers))

    for process in processes:
        process.join()

    return total


def run() -> tuple[int, float]:
    start_time = time.perf_counter()
    result = calculate_sum()
    elapsed = time.perf_counter() - start_time
    return result, elapsed


if __name__ == "__main__":
    result, elapsed = run()
    print(f"[multiprocessing] sum({START}..{END}) = {result}")
    print(f"[multiprocessing] time = {elapsed:.4f} s")
