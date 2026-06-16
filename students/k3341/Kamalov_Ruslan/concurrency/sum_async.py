import asyncio
from time import perf_counter

LIMIT = 10_000_000_000_000
WORKERS = 8


async def calculate_sum(start: int, end: int) -> int:
    await asyncio.sleep(0)
    return (start + end) * (end - start + 1) // 2


def split_ranges(limit: int, parts: int) -> list[tuple[int, int]]:
    step = limit // parts
    ranges = []
    current = 1
    for index in range(parts):
        end = limit if index == parts - 1 else current + step - 1
        ranges.append((current, end))
        current = end + 1
    return ranges


async def main() -> None:
    started_at = perf_counter()
    results = await asyncio.gather(*(calculate_sum(start, end) for start, end in split_ranges(LIMIT, WORKERS)))
    print({"approach": "asyncio", "sum": sum(results), "seconds": round(perf_counter() - started_at, 6)})


if __name__ == "__main__":
    asyncio.run(main())
