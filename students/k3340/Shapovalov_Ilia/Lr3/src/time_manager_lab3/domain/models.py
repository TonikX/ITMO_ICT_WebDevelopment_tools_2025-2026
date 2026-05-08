from dataclasses import dataclass


@dataclass(frozen=True)
class ParsedPage:
    url: str
    title: str | None
    source: str
    status: str
    error: str | None = None
