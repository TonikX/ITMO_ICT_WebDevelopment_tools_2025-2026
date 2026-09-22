import argparse
import json
import statistics
import subprocess
import sys
from dataclasses import dataclass, field

from common.bench import RESULT_MARKER

TASK1 = [
    ("threading", ["-m", "task1.threading_sum"]),
    ("multiprocessing", ["-m", "task1.multiprocessing_sum"]),
    ("asyncio", ["-m", "task1.async_sum"]),
    ("asyncio + to_thread", ["-m", "task1.async_sum", "--to-thread"]),
]

TASK2 = [
    ("threading", ["-m", "task2.threading_parser"]),
    ("multiprocessing", ["-m", "task2.multiprocessing_parser"]),
    ("asyncio + aiohttp", ["-m", "task2.async_parser"]),
]


@dataclass(slots=True)
class Measurement:
    label: str
    times: list[float] = field(default_factory=list)
    facts: dict = field(default_factory=dict)

    @property
    def best(self) -> float:
        return min(self.times)

    @property
    def typical(self) -> float:
        return statistics.median(self.times)


def run_once(argv: list[str]) -> tuple[float, dict]:
    """Запускает программу и выдёргивает из её вывода строку с результатом."""
    process = subprocess.run(
        [sys.executable, *argv, "--json"], capture_output=True, text=True, check=True
    )

    for line in reversed(process.stdout.splitlines()):
        if line.startswith(RESULT_MARKER):
            payload = json.loads(line.removeprefix(RESULT_MARKER))
            return payload.pop("elapsed"), payload

    raise RuntimeError(f"программа {' '.join(argv)} не вернула результат:\n{process.stdout}")


def measure(plan: list[tuple[str, list[str]]], repeat: int) -> list[Measurement]:
    results = []
    for label, argv in plan:
        measurement = Measurement(label)
        for attempt in range(1, repeat + 1):
            print(f"  {label}: прогон {attempt}/{repeat}...", flush=True)
            elapsed, facts = run_once(argv)
            measurement.times.append(elapsed)
            measurement.facts = facts
        results.append(measurement)
    return results


def print_table(title: str, measurements: list[Measurement]) -> None:
    baseline = min(measurement.typical for measurement in measurements)

    print(f"\n{title}")
    print(f"{'Подход':22} | {'Время, с':>9} | {'Лучшее, с':>10} | {'Медленнее лучшего':>18}")
    print("-" * 22 + "-+-" + "-" * 9 + "-+-" + "-" * 10 + "-+-" + "-" * 18)
    for measurement in measurements:
        ratio = measurement.typical / baseline
        print(
            f"{measurement.label:22} | {measurement.typical:9.3f} | "
            f"{measurement.best:10.3f} | {ratio:17.2f}x"
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="Сравнение подходов из ЛР2")
    parser.add_argument(
        "--repeat", type=int, default=1, help="сколько раз запускать каждую программу"
    )
    parser.add_argument("--only", choices=("task1", "task2"), help="прогнать только одну задачу")
    args = parser.parse_args()

    if args.only != "task2":
        print("Задача 1. Сумма 1..N")
        print_table("Задача 1 — суммирование", measure(TASK1, args.repeat))

    if args.only != "task1":
        print("\nЗадача 2. Парсинг страниц")
        print_table("Задача 2 — парсинг и запись в БД", measure(TASK2, args.repeat))


if __name__ == "__main__":
    main()
