from __future__ import annotations

import asyncio
import time

try:
    from .common import build_parser, calculate_range_sum, print_result, split_range, sum_partials
except ImportError:
    from common import build_parser, calculate_range_sum, print_result, split_range, sum_partials


async def calculate_sum(start: int, end: int, method: str = "formula") -> int:
    await asyncio.sleep(0)
    return calculate_range_sum(start, end, method)


async def run_async(workers: int, limit: int, method: str = "formula") -> tuple[int, float]:
    ranges = split_range(limit, workers)
    started_at = time.perf_counter()
    partial_sums = await asyncio.gather(*(calculate_sum(start, end, method) for start, end in ranges))
    elapsed = time.perf_counter() - started_at
    return sum_partials(partial_sums), elapsed


def run(workers: int, limit: int, method: str = "formula") -> tuple[int, float]:
    return asyncio.run(run_async(workers=workers, limit=limit, method=method))


def main() -> None:
    parser = build_parser("Sum numbers with asyncio")
    args = parser.parse_args()
    result, elapsed = run(workers=args.workers, limit=args.limit, method=args.method)
    print_result("asyncio", args.limit, args.workers, args.method, result, elapsed)


if __name__ == "__main__":
    main()
