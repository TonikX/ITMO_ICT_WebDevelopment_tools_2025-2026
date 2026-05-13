import time
import asyncio
from threading_parser import main_threading
from multiprocessing_parser import main_multiprocessing
from async_parser import main_async
from db_manager import db

URLS = [
    'https://store.steampowered.com/app/1962700/Subnautica_2/',
    'https://store.steampowered.com/app/1091500/Cyberpunk_2077/',
    'https://store.steampowered.com/app/1172470/Apex_Legends/',
    'https://store.steampowered.com/app/2357570/Overwatch/',
    'https://store.steampowered.com/app/553850/HELLDIVERS_2/',
    'https://store.steampowered.com/app/534380/Dying_Light_2_Stay_Human_Reloaded_Edition/',
]


async def run_async_wrapper(urls):
    return await main_async(urls)


def cleanup():
    """Закрываем соединения с БД"""
    db.close_sync_pool()
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(db.close_async_pool())
        loop.close()
    except Exception as e:
        print(f"")
def main():
    print("-" * 60)
    print("Сравнение подходов")
    print("-" * 60)
    print(f"URL для парсинга: {len(URLS)}\n")

    try:
        print("1. Threading подход:")
        start = time.time()
        results_th = main_threading(URLS)
        th_time = time.time() - start
        print(f" {len(results_th)}/{len(URLS)} страниц за {th_time:.2f} сек\n")

        print("2. Multiprocessing подход:")
        start = time.time()
        results_mp = main_multiprocessing(URLS, num_processes=4)
        mp_time = time.time() - start
        print(f" {len(results_mp)}/{len(URLS)} страниц за {mp_time:.2f} сек\n")

        print("3. Async подход:")
        start = time.time()
        results_as = asyncio.run(run_async_wrapper(URLS))
        as_time = time.time() - start
        print(f" {len(results_as)}/{len(URLS)} страниц за {as_time:.2f} сек\n")

        print("-" * 60)
        print("РЕЗУЛЬТАТЫ:")
        print(f"Threading: {th_time:.2f} сек")
        print(f"Multiprocessing: {mp_time:.2f} сек")
        print(f"Async: {as_time:.2f} сек")

        fastest = min([(th_time, "Threading"), (mp_time, "Multiprocessing"), (as_time, "Async")])
        print(f"\nСамый быстрый: {fastest[1]} ({fastest[0]:.2f} сек)")

        print("\n" + "-" * 60)
        print("СОХРАНЁННЫЕ СТРАНИЦЫ:")
        pages = db.get_all_pages_sync()
        for id, url, title, parsed_at in pages[:5]:
            print(f"  {id}. {title[:50]} - {url}")

    finally:
        cleanup()


if __name__ == '__main__':
    main()