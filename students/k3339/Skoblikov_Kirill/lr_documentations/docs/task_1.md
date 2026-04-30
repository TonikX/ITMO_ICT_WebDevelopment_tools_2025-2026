# Задание: Напишите три различных программы на Python, использующие каждый из подходов: threading, multiprocessing и async.

## Подробности: Каждая программа должна решать считать сумму всех чисел от 1 до 10000000000000. Разделите вычисления на несколько параллельных задач для ускорения выполнения.

### Реализация:

#### `async_calculate_sum.py:`
Создается список из 10 корутин, каждая из них ставится в очередь событийного цикла
```python
import asyncio
import time


async def calculate_sum(strt: int) -> int:
    await asyncio.sleep(0)
    return sum(range(strt, 1000000001, 10))


async def main():
    start = time.time()
    tasks = [calculate_sum(i) for i in range(1, 11)]
    results = await asyncio.gather(*tasks)
    end = time.time()
    total_sum = sum(results)
    print(f"Итоговая сумма: {total_sum}")
    print(f"Время работы: {end - start}")


if __name__ == "__main__":
    asyncio.run(main())
```

#### `multiprocessing_calculate_sum.py:`
Создается очередь для передачи результатов из дочерних процессов в родительский. Создается и запускается 10 процессов,
родительский блокируется до завершения всех дочерних процессов, после окончания работы процессов, результаты суммируются
```python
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
```

#### `threadings_calculate_sum.py:`
Создается очередь для передачи результатов. Создается и запускается 10 потоков, а главный блокируется до завершения
работы остальных
```python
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
```

## Сравнение результатов:

|       | Asyncio    | Multyprocessing | Threading  |
|-------|------------|-----------------|------------|
| Время | 32.95 сек. | 6.36 сек.       | 33.45 сек. |

## Итог:
Мультипроцессинг показал результаты гораздо лучше, чем у конкурентов, связано это с тем, что asyncio работает в одном
потоке и не предназначен для cpu-bound операций. Threading, несмотря на, то, что создает несколько потоков, показал результат
похожий на результат asyncio, так как GIL (Global Interpreter Lock) блокирует выполнение cpu-bound операций в разных потоках
