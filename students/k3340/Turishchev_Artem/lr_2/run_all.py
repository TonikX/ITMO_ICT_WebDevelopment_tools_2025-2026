from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path


SCRIPTS = [
    "threading_sum.py",
    "multiprocessing_sum.py",
    "async_sum.py",
]


def run_script(script: str) -> None:
    path = Path(__file__).with_name(script)
    started_at = time.perf_counter()
    completed = subprocess.run(
        [sys.executable, str(path)],
        check=True,
        capture_output=True,
        text=True,
    )
    elapsed = time.perf_counter() - started_at

    print("=" * 60)
    print(completed.stdout.strip())
    print(f"Total process time: {elapsed:.6f} seconds")


def main() -> None:
    for script in SCRIPTS:
        run_script(script)


if __name__ == "__main__":
    main()
