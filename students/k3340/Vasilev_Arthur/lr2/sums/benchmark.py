import argparse
from statistics import median

from sums.async_sum import run as run_asyncio
from sums.common import DEFAULT_WORKERS, LIMIT, expected_sum
from sums.multiprocessing_sum import run as run_multiprocessing
from sums.threading_sum import run as run_threading


def main() -> None:
    parser = argparse.ArgumentParser(description="Сравнение программ вычисления суммы")
    parser.add_argument("--limit", type=int, default=LIMIT)
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--repeats", type=int, default=5)
    args = parser.parse_args()

    approaches = (
        ("threading", run_threading),
        ("multiprocessing", run_multiprocessing),
        ("asyncio", run_asyncio),
    )
    rows: list[tuple[str, float]] = []

    for name, runner in approaches:
        measurements = [runner(args.limit, args.workers)[1] for _ in range(args.repeats)]
        rows.append((name, median(measurements)))

    print(f"Контрольная сумма: {expected_sum(args.limit)}")
    print("| Подход | Медианное время, с |")
    print("|---|---:|")
    for name, elapsed in rows:
        print(f"| {name} | {elapsed:.6f} |")


if __name__ == "__main__":
    main()
