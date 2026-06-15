import asyncio
import time

from Utils import N, WORKERS, split_range, print_result


async def calculate_sum(start: int, end: int) -> int:
    return (start + end) * (end - start + 1) // 2


async def main_async() -> None:
    ranges = split_range(N, WORKERS)

    start_time = time.perf_counter()

    tasks = [
        calculate_sum(start, end)
        for start, end in ranges
    ]

    results = await asyncio.gather(*tasks)

    total_sum = sum(results)

    end_time = time.perf_counter()
    duration = end_time - start_time

    print_result("asyncio", total_sum, duration)


if __name__ == "__main__":
    asyncio.run(main_async())