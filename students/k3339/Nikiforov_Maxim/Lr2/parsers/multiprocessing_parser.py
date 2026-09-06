from concurrent.futures import ProcessPoolExecutor
import multiprocessing
from time import perf_counter

import requests

from Lr2.common.parser_utils import DEFAULT_URLS, ParseResult, extract_title, save_result


def parse_and_save(url: str) -> ParseResult:
    response = requests.get(url, timeout=15, headers={"User-Agent": "finance-lab-parser/1.0"})
    response.raise_for_status()
    result = ParseResult(url=url, title=extract_title(response.content), approach="multiprocessing")
    save_result(result)
    print(result)
    return result


def run(urls: list[str] = DEFAULT_URLS, workers: int = 4) -> list[ParseResult]:
    with ProcessPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(parse_and_save, urls))


if __name__ == "__main__":
    multiprocessing.freeze_support()
    started = perf_counter()
    run()
    print(f"multiprocessing parser seconds={perf_counter() - started:.3f}")
