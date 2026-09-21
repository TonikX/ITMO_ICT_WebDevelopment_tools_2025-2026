import argparse

from parsing.async_parser import run as run_asyncio
from parsing.common import DEFAULT_WORKERS, URLS
from parsing.multiprocessing_parser import run as run_multiprocessing
from parsing.storage import DEFAULT_OWNER_ID
from parsing.threading_parser import run as run_threading


def main() -> None:
    parser = argparse.ArgumentParser(description="Сравнение программ парсинга")
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS)
    parser.add_argument("--owner-id", type=int, default=DEFAULT_OWNER_ID)
    args = parser.parse_args()

    approaches = (
        ("threading", run_threading),
        ("multiprocessing", run_multiprocessing),
        ("asyncio", run_asyncio),
    )
    rows: list[tuple[str, int, float]] = []

    for name, runner in approaches:
        results, elapsed = runner(URLS, args.workers, args.owner_id)
        successful = sum("task_id" in result for result in results)
        rows.append((name, successful, elapsed))

    print("| Подход | Успешно | Время, с |")
    print("|---|---:|---:|")
    for name, successful, elapsed in rows:
        print(f"| {name} | {successful}/{len(URLS)} | {elapsed:.3f} |")


if __name__ == "__main__":
    main()
