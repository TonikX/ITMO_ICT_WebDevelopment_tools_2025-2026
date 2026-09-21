from task1.async_sum import run as run_async_sum
from task1.common import expected_sum, split_range
from task1.multiprocessing_sum import run as run_multiprocessing_sum
from task1.threading_sum import run as run_threading_sum


def test_split_range_covers_every_number_once() -> None:
    ranges = split_range(limit=10, workers=3)

    assert ranges == [(1, 4), (5, 7), (8, 10)]


def test_sum_implementations_return_expected_result() -> None:
    limit = 1000
    expected = expected_sum(limit)

    threading_result, _ = run_threading_sum(workers=4, limit=limit)
    multiprocessing_result, _ = run_multiprocessing_sum(workers=4, limit=limit)
    async_result, _ = run_async_sum(workers=4, limit=limit)

    assert threading_result == expected
    assert multiprocessing_result == expected
    assert async_result == expected


def test_iterative_mode_returns_expected_result() -> None:
    limit = 100
    expected = expected_sum(limit)

    threading_result, _ = run_threading_sum(workers=4, limit=limit, method="iterative")
    multiprocessing_result, _ = run_multiprocessing_sum(workers=4, limit=limit, method="iterative")
    async_result, _ = run_async_sum(workers=4, limit=limit, method="iterative")

    assert threading_result == expected
    assert multiprocessing_result == expected
    assert async_result == expected
