import multiprocessing
import requests
from bs4 import BeautifulSoup
from db_manager import db


def parse_and_save_worker(url):
    """Рабочая функция для процесса"""
    try:
        print(f"[Multiprocessing] Начало парсинга: {url}")
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, 'lxml')
        title = soup.title.string.strip() if soup.title else "No title"

        if db.save_page_sync(url, title):
            print(f"[Multiprocessing] Успешно: {url} -> {title}")
            return (url, title, True)
    except Exception as e:
        print(f"[Multiprocessing] Ошибка {url}: {e}")
        return (url, None, False)


def main_multiprocessing(urls, num_processes=4):
    db.create_tables_sync()

    with multiprocessing.Pool(processes=num_processes) as pool:
        results = pool.map(parse_and_save_worker, urls)

    return [r for r in results if r[2]]