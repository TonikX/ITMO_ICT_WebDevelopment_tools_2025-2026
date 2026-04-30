import time
import threading
import queue


def calculate_sum(strt: int, que: queue.Queue) -> None:
    que.put(sum(range(strt, 1000000001, 10)))


start = time.time()
q = queue.Queue()
threads = [threading.Thread(target=calculate_sum, args=(i, q)) for i in range(1, 11)]
for thread in threads:
    thread.start()

for thread in threads:
    thread.join()

results = [q.get() for i in range(10)]
end = time.time()

total_sum = sum(results)
print(f"Итоговая сумма: {total_sum}")
print(f"Время работы: {end - start}")
