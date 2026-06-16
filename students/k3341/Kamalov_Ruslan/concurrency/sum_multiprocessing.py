from multiprocessing import Pool, cpu_count
from time import perf_counter

LIMIT = 10_000_000_000_000
WORKERS = min(cpu_count(), 8)


def calculate_sum(bounds: tuple[int, int]) -> int:
    start, end = bounds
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


def main() -> None:
    started_at = perf_counter()
    with Pool(WORKERS) as pool:
        results = pool.map(calculate_sum, split_ranges(LIMIT, WORKERS))
    print({"approach": "multiprocessing", "sum": sum(results), "seconds": round(perf_counter() - started_at, 6)})


if __name__ == "__main__":
    main()
