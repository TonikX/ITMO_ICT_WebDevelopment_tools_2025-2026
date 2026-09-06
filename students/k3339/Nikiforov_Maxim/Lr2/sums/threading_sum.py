import argparse
from concurrent.futures import ThreadPoolExecutor
from time import perf_counter

from Lr2.common.sum_utils import combine, partial_sum, split_range

LIMIT = 10_000_000_000_000


def calculate_sum(limit: int = LIMIT, workers: int = 4) -> int:
    chunks = split_range(limit, workers)
    with ThreadPoolExecutor(max_workers=workers) as executor:
        return combine(executor.map(partial_sum, chunks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    started = perf_counter()
    result = calculate_sum(args.limit, args.workers)
    print(f"threading: sum={result}; seconds={perf_counter() - started:.6f}")
