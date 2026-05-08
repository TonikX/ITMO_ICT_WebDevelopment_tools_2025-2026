from dataclasses import dataclass
from enum import StrEnum


class Approach(StrEnum):
    threading = "threading"
    multiprocessing = "multiprocessing"
    async_io = "async"


@dataclass(frozen=True)
class SumResult:
    approach: Approach
    limit: int
    workers: int
    result: int
    elapsed_seconds: float


@dataclass(frozen=True)
class ParsedPage:
    url: str
    title: str | None
    approach: Approach
    status: str
    error: str | None = None


@dataclass(frozen=True)
class ParseResult:
    approach: Approach
    saved_count: int
    elapsed_seconds: float
