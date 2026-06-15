import multiprocessing
import time

from Utils import N, WORKERS, split_range, print_result


def calculate_sum(start: int, end: int) -> int:
    return (start + end) * (end - start + 1) // 2


def main() -> None:
    ranges = split_range(N, WORKERS)

    start_time = time.perf_counter()

    with multiprocessing.Pool(processes=WORKERS) as pool:
        results = pool.starmap(calculate_sum, ranges)

    total_sum = sum(results)

    end_time = time.perf_counter()
    duration = end_time - start_time

    print_result("multiprocessing", total_sum, duration)


if __name__ == "__main__":
    main()