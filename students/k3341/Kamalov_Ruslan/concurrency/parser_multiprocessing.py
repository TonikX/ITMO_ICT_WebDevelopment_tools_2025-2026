from multiprocessing import Pool, cpu_count
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parents[1]))

from concurrency.parser_common import parse_and_save, run_and_measure


def run(urls: list[str]) -> None:
    with Pool(min(cpu_count(), len(urls))) as pool:
        pool.map(parse_and_save, urls)


if __name__ == "__main__":
    run_and_measure("multiprocessing", run)
