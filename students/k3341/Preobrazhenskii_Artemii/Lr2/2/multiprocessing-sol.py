import multiprocessing as mp
import time

from parser import URLS, fetch
from saver import ensure_user, save_task


def parse_and_save(url):
    title, description, deadline, priority = fetch(url)
    save_task(title, description, deadline, priority)
    print(url, "->", title)


if __name__ == "__main__":
    ensure_user()

    start_time = time.time()

    with mp.Pool(len(URLS)) as pool:
        pool.map(parse_and_save, URLS)

    end_time = time.time()

    print("Time:", end_time - start_time)
