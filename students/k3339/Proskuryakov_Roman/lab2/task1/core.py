import argparse
import os
from collections.abc import Callable

from common.bench import report

DEFAULT_N = 1_000_000_000
DEFAULT_WORKERS = os.cpu_count() or 4


def calculate_sum(start: int, end: int) -> int:
    total = 0
    for value in range(start, end + 1):
        total += value
    return total


def split_range(n: int, parts: int) -> list[tuple[int, int]]:
    size, remainder = divmod(n, parts)
    ranges: list[tuple[int, int]] = []
    start = 1
    for index in range(parts):
        stop = start + size - 1 + (1 if index < remainder else 0)
        ranges.append((start, stop))
        start = stop + 1
    return ranges


def expected_sum(n: int) -> int:
    return n * (n + 1) // 2


def parse_args(
    description: str, extend: Callable[[argparse.ArgumentParser], None] | None = None
) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("-n", type=int, default=DEFAULT_N, help="верхняя граница суммы")
    parser.add_argument("-w", "--workers", type=int, default=DEFAULT_WORKERS, help="число подзадач")
    parser.add_argument("--json", action="store_true", help="добавить строку с результатом в JSON")
    if extend is not None:
        extend(parser)
    return parser.parse_args()


def report_sum(title: str, n: int, workers: int, total: int, elapsed: float) -> None:
    report(
        title,
        elapsed,
        {
            "N": f"{n:,}".replace(",", " "),
            "Подзадач": workers,
            "Результат": f"{total:,}".replace(",", " "),
            "Совпал с формулой": "да" if total == expected_sum(n) else "НЕТ",
        },
    )
