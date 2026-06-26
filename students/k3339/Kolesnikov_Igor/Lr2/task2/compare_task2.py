"""Запуск всех трёх парсеров задачи 2 и вывод сравнительной таблицы."""
import async_parser
import multiprocessing_parser
import threading_parser
from urls import URLS


def main() -> None:
    print(f"URL в наборе: {len(URLS)}\n")

    print("=== threading ===")
    threading_time = threading_parser.run()
    print("\n=== multiprocessing ===")
    multiprocessing_time = multiprocessing_parser.run()
    print("\n=== asyncio ===")
    asyncio_time = async_parser.run()

    print("\nСравнительная таблица:")
    print(f"{'Подход':<18}{'URL':<8}{'Время, с':<12}")
    print("-" * 38)
    print(f"{'threading':<18}{len(URLS):<8}{threading_time:<12.4f}")
    print(f"{'multiprocessing':<18}{len(URLS):<8}{multiprocessing_time:<12.4f}")
    print(f"{'asyncio':<18}{len(URLS):<8}{asyncio_time:<12.4f}")


if __name__ == "__main__":
    main()
