import multiprocessing
import time
import queue


def calculate_sum(strt: int, que: queue.Queue) -> None:
    que.put(sum(range(strt, 1000000001, 10)))


def main():
    start = time.time()
    q = multiprocessing.Queue()
    processes = [multiprocessing.Process(target=calculate_sum, args=(i, q)) for i in range(1, 11)]
    for proc in processes:

        proc.start()
    for proc in processes:
        proc.join()

    results = [q.get() for _ in range(10)]
    end = time.time()
    total_sum = sum(results)
    print(f"Итоговая сумма: {total_sum}")
    print(f"Время работы: {end - start}")


if __name__ == "__main__":
    main()
