from collections.abc import Sequence

LIMIT = 10_000_000_000_000
DEFAULT_WORKERS = 4


def split_range(limit: int, parts: int) -> list[tuple[int, int]]:
    """Разделить диапазон 1..limit на почти равные непустые части."""
    if limit < 1:
        raise ValueError("limit должен быть положительным")
    if parts < 1:
        raise ValueError("parts должен быть положительным")

    parts = min(parts, limit)
    size, remainder = divmod(limit, parts)
    ranges: list[tuple[int, int]] = []
    start = 1

    for index in range(parts):
        chunk_size = size + (1 if index < remainder else 0)
        end = start + chunk_size - 1
        ranges.append((start, end))
        start = end + 1

    return ranges


def range_sum(start: int, end: int) -> int:
    """Сумма арифметической прогрессии от start до end включительно."""
    return (start + end) * (end - start + 1) // 2


def expected_sum(limit: int) -> int:
    return limit * (limit + 1) // 2


def validate_result(result: int, limit: int) -> None:
    if result != expected_sum(limit):
        raise RuntimeError("Получена неправильная сумма")


def print_result(approach: str, result: int, elapsed: float, workers: int) -> None:
    print(f"Подход: {approach}")
    print(f"Количество задач: {workers}")
    print(f"Сумма: {result}")
    print(f"Время: {elapsed:.6f} с")


def combine(parts: Sequence[int]) -> int:
    return sum(parts)
