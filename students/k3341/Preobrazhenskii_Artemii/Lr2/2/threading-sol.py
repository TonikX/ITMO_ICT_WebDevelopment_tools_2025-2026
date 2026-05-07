import threading
import time

from parser import URLS, fetch
from saver import ensure_user, save_task


def parse_and_save(url):
    title, description, deadline, priority = fetch(url)
    save_task(title, description, deadline, priority)
    print(url, "->", title)


if __name__ == "__main__":
    ensure_user()

    threads = []

    start_time = time.time()

    for url in URLS:
        thread = threading.Thread(target=parse_and_save, args=(url,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    end_time = time.time()

    print("Time:", end_time - start_time)
