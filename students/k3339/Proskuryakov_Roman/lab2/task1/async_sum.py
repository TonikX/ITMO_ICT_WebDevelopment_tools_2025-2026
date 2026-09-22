import argparse
import asyncio

from common.bench import Timer

from .core import calculate_sum, parse_args, report_sum, split_range


def add_to_thread_flag(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--to-thread",
        action="store_true",
        help="отдавать подзадачи в пул потоков через asyncio.to_thread",
    )


async def coroutine_sum(start: int, end: int) -> int:
    return calculate_sum(start, end)


async def run(ranges: list[tuple[int, int]], to_thread: bool) -> int:
    if to_thread:
        tasks = [asyncio.to_thread(calculate_sum, start, end) for start, end in ranges]
    else:
        tasks = [coroutine_sum(start, end) for start, end in ranges]
    return sum(await asyncio.gather(*tasks))


def main() -> None:
    args = parse_args("Сумма 1..N через asyncio", extend=add_to_thread_flag)

    ranges = split_range(args.n, args.workers)

    with Timer() as timer:
        total = asyncio.run(run(ranges, args.to_thread))

    suffix = " (to_thread)" if args.to_thread else ""
    report_sum(f"Задача 1 · asyncio{suffix}", args.n, args.workers, total, timer.elapsed)


if __name__ == "__main__":
    main()
