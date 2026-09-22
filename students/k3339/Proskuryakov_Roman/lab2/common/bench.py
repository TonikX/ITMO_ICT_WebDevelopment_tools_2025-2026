import json
import sys
import time
from collections.abc import Iterable, Mapping
from typing import Any, Self

RESULT_MARKER = "@@RESULT@@"


class Timer:
    """Контекстный менеджер вокруг perf_counter"""

    __slots__ = ("elapsed", "_started")

    def __init__(self) -> None:
        self.elapsed = 0.0
        self._started = 0.0

    def __enter__(self) -> Self:
        self._started = time.perf_counter()
        return self

    def __exit__(self, *_: object) -> None:
        self.elapsed = time.perf_counter() - self._started


def wants_json() -> bool:
    return "--json" in sys.argv


def report(title: str, elapsed: float, facts: Mapping[str, Any], lines: Iterable[str] = ()) -> None:
    """Печатает итог прогона: шапка, факты, при необходимости построчные детали."""
    print(f"\n=== {title} ===")

    width = max((len(key) for key in facts), default=0)
    for key, value in facts.items():
        print(f"  {key.ljust(width)} : {value}")
    print(f"  {'Время'.ljust(width)} : {elapsed:.3f} с")

    for line in lines:
        print(f"    {line}")

    if wants_json():
        payload = {"title": title, "elapsed": elapsed, **dict(facts)}
        print(f"{RESULT_MARKER} {json.dumps(payload, ensure_ascii=False)}")
