import asyncio
import time

n = 100_000_000
task_count = 8

def calculate_sum(parts):
    return sum(parts)

def calculate_sum_ranges(start, end):
    return sum(i for i in range(start, end + 1))

def split_ranges(n, count):
    length = n // count
    ranges = []
    start = 1

    for i in range(count):
        end = start + length - 1
        if i == count - 1:
            end = n
        ranges.append((start, end))
        start = end + 1

    return ranges

async def main():
    ranges = split_ranges(n, task_count)

    start_time = time.time()

    tasks = [
        asyncio.to_thread(calculate_sum_ranges, start, end)
        for start, end in ranges
    ]

    sums = await asyncio.gather(*tasks)

    end_time = time.time()

    print(calculate_sum(sums))
    print("Time:", end_time - start_time)

if __name__ == "__main__":
    asyncio.run(main())
