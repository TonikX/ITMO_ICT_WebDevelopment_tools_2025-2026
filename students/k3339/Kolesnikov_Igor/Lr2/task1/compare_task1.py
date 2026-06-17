"""Запуск всех трёх реализаций задачи 1 и вывод сравнительной таблицы."""
import async_sum
import multiprocessing_sum
import threading_sum


def main() -> None:
    print(f"Диапазон: {threading_sum.START}..{threading_sum.END}, "
          f"воркеров: {threading_sum.WORKERS}\n")

    implementations = [
        ("threading", threading_sum.run),
        ("multiprocessing", multiprocessing_sum.run),
        ("asyncio", async_sum.run),
    ]

    rows = []
    for name, run in implementations:
        result, elapsed = run()
        rows.append((name, result, elapsed))

    print(f"{'Подход':<18}{'Результат':<22}{'Время, с':<12}")
    print("-" * 52)
    for name, result, elapsed in rows:
        print(f"{name:<18}{result:<22}{elapsed:<12.4f}")


if __name__ == "__main__":
    main()
