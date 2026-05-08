import asyncio
import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")

from time_manager_lab2.application.parsing_service import extract_title
from time_manager_lab2.application.sum_service import (
    arithmetic_sum,
    calculate_sum_async,
    calculate_sum_multiprocessing,
    calculate_sum_threading,
    chunk_ranges,
)
from time_manager_lab2.domain.models import Approach, ParsedPage
from time_manager_lab2.infra.persistence.database import SessionFactory, create_schema, drop_schema
from time_manager_lab2.infra.persistence.repository import ParsedPageRepository


def test_chunk_ranges_cover_limit() -> None:
    ranges = chunk_ranges(limit=100, workers=6)
    assert ranges[0] == (1, 16)
    assert ranges[-1] == (81, 100)
    assert sum(arithmetic_sum(start, end) for start, end in ranges) == 5050


def test_all_sum_approaches_return_same_result() -> None:
    expected = 1000 * 1001 // 2
    assert calculate_sum_threading(limit=1000, workers=4).result == expected
    assert calculate_sum_multiprocessing(limit=1000, workers=4).result == expected
    assert asyncio.run(calculate_sum_async(limit=1000, workers=4)).result == expected


def test_extract_title() -> None:
    assert extract_title("<html><head><title>Example Domain</title></head></html>") == "Example Domain"


def test_repository_saves_pages() -> None:
    drop_schema()
    create_schema()
    with SessionFactory() as session:
        repository = ParsedPageRepository(session)
        count = repository.save_many(
            [ParsedPage(url="https://example.com", title="Example", approach=Approach.threading, status="ok")]
        )
        assert count == 1
        assert repository.list_recent()[0].title == "Example"
