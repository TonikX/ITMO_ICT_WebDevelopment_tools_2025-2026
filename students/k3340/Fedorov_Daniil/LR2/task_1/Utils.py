N = 10_000_000_000_000
WORKERS = 4


def split_range(n: int, workers: int) -> list[tuple[int, int]]:
    chunk_size = n // workers
    ranges = []
    start = 1
    for i in range(workers):
        if i == workers - 1:
            end = n
        else:
            end = start + chunk_size - 1

        ranges.append((start, end))
        start = end + 1

    return ranges

def print_result(approach: str, total_sum: int, duration: float) -> None:
    print(f"Подход: {approach}")
    print(f"Сумма: {total_sum}")
    print(f"Время выполнения: {duration:.6f} секунд")