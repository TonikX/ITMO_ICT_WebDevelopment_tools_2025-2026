import threading
from time import time
from multyprocessing_parser import parse_and_save


if __name__ == "__main__":
    urls = [
        'https://habr.com/ru/all/page11/',
        'https://habr.com/ru/all/page12/',
        'https://habr.com/ru/all/page13/',
        'https://habr.com/ru/all/page14/',
        'https://habr.com/ru/all/page15/',
    ]

    start = time()
    threads = []
    for url in urls:
        thread = threading.Thread(target=parse_and_save, args=(url,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    end = time()
    print(f"Threading time: {end - start} seconds")
