from pathlib import Path
import sys
from threading import Thread

sys.path.append(str(Path(__file__).resolve().parents[1]))

from concurrency.parser_common import parse_and_save, run_and_measure


def run(urls: list[str]) -> None:
    threads = [Thread(target=parse_and_save, args=(url,)) for url in urls]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()


if __name__ == "__main__":
    run_and_measure("threading", run)
