import asyncio
from time import perf_counter

from Lr2.sums.async_sum import calculate_sum as async_sum
from Lr2.sums.multiprocessing_sum import calculate_sum as multiprocessing_sum
from Lr2.sums.threading_sum import calculate_sum as threading_sum


def timed(name: str, callback) -> tuple[str, int, float]:
    started = perf_counter()
    result = callback()
    return name, result, perf_counter() - started


def main() -> None:
    rows = [
        timed("threading", threading_sum),
        timed("multiprocessing", multiprocessing_sum),
        timed("asyncio", lambda: asyncio.run(async_sum())),
    ]
    expected = 10_000_000_000_000 * (10_000_000_000_000 + 1) // 2
    print("| Подход | Результат верен | Время, с |")
    print("|---|---:|---:|")
    for name, result, seconds in rows:
        print(f"| {name} | {result == expected} | {seconds:.6f} |")


if __name__ == "__main__":
    main()
