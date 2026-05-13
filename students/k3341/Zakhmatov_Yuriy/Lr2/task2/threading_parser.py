import threading
import requests
from bs4 import BeautifulSoup
from db_manager import db


class ThreadingParser:
    def __init__(self, urls, num_threads=4):
        self.urls = urls
        self.num_threads = num_threads
        self.results = []
        self.lock = threading.Lock()

    def parse_and_save(self, url):
        try:
            print(f"[Threading] Начало парсинга: {url}")
            response = requests.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'lxml')
            title = soup.title.string.strip() if soup.title else "No title"

            # Используем единый метод сохранения
            if db.save_page_sync(url, title):
                with self.lock:
                    self.results.append((url, title))
                print(f"[Threading] Успешно: {url} -> {title}")
        except Exception as e:
            print(f"[Threading] Ошибка {url}: {e}")

    def run(self):
        db.create_tables_sync()

        threads = [threading.Thread(target=self.parse_and_save, args=(url,))
                   for url in self.urls]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        return self.results


def main_threading(urls):
    parser = ThreadingParser(urls)
    return parser.run()