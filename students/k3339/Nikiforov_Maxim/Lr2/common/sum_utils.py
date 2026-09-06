from collections.abc import Iterable


def split_range(limit: int, workers: int) -> list[tuple[int, int]]:
    if limit < 1:
        raise ValueError("limit must be positive")
    if workers < 1:
        raise ValueError("workers must be positive")
    workers = min(workers, limit)
    chunk_size, remainder = divmod(limit, workers)
    chunks: list[tuple[int, int]] = []
    start = 1
    for index in range(workers):
        size = chunk_size + (1 if index < remainder else 0)
        end = start + size - 1
        chunks.append((start, end))
        start = end + 1
    return chunks


def partial_sum(bounds: tuple[int, int]) -> int:
    """Return an inclusive arithmetic-series sum in O(1)."""
    start, end = bounds
    count = end - start + 1
    return (start + end) * count // 2


def combine(parts: Iterable[int]) -> int:
    return sum(parts)
