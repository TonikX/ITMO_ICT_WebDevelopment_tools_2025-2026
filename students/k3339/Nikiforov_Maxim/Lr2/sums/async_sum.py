import argparse
import asyncio
from time import perf_counter

from Lr2.common.sum_utils import combine, partial_sum, split_range

LIMIT = 10_000_000_000_000


async def calculate_part(bounds: tuple[int, int]) -> int:
    # Yielding makes the scheduling point explicit; the formula itself is CPU work.
    await asyncio.sleep(0)
    return partial_sum(bounds)


async def calculate_sum(limit: int = LIMIT, workers: int = 4) -> int:
    tasks = [asyncio.create_task(calculate_part(chunk)) for chunk in split_range(limit, workers)]
    return combine(await asyncio.gather(*tasks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    started = perf_counter()
    result = asyncio.run(calculate_sum(args.limit, args.workers))
    print(f"asyncio: sum={result}; seconds={perf_counter() - started:.6f}")
