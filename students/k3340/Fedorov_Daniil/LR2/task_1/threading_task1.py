import threading
import time
from Utils import N, WORKERS, split_range, print_result

def calculate_sum(start: int, end: int) -> int:
    return (start + end) * (end - start + 1) // 2


def worker(index: int, start: int, end: int, results: list[int]) -> None:
    results[index] = calculate_sum(start, end)


def main() -> None:
    ranges = split_range(N, WORKERS)

    threads = []
    results = [0] * WORKERS

    start_time = time.perf_counter()

    for index, (start, end) in enumerate(ranges):
        thread = threading.Thread(
            target=worker,
            args=(index, start, end, results)
        )

        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    total_sum = sum(results)

    end_time = time.perf_counter()
    duration = end_time - start_time

    print_result("threading", total_sum, duration)


if __name__ == "__main__":
    main()