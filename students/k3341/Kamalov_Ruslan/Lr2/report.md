# Лабораторная работа 2

Студент: Камалов Руслан, К3341.

## Задача 1

Сумма чисел от `1` до `10000000000000` считается тремя программами:

| Подход | Файл | Особенность |
| --- | --- | --- |
| threading | `concurrency/sum_threading.py` | несколько потоков, вычисление по диапазонам |
| multiprocessing | `concurrency/sum_multiprocessing.py` | несколько процессов через `Pool` |
| asyncio | `concurrency/sum_async.py` | корутины и `asyncio.gather` |

Во всех вариантах используется функция `calculate_sum()`. Для практичности диапазон считается формулой арифметической прогрессии, поэтому программы завершаются быстро и показывают накладные расходы выбранного подхода.

| Подход | Ожидаемое поведение |
| --- | --- |
| threading | минимальная польза для CPU-bound задачи из-за GIL |
| multiprocessing | лучший вариант для настоящих CPU-bound вычислений |
| asyncio | полезен для I/O-bound задач, не ускоряет вычисления CPU само по себе |

| Подход | Время локального запуска, сек |
| --- | --- |
| threading | 0.000528 |
| multiprocessing | 0.097283 |
| asyncio | 0.000130 |

## Задача 2

Парсинг страниц реализован тремя программами:

| Подход | Файл | База данных |
| --- | --- | --- |
| threading | `concurrency/parser_threading.py` | таблица `parsedpage` |
| multiprocessing | `concurrency/parser_multiprocessing.py` | таблица `parsedpage` |
| asyncio | `concurrency/parser_async.py` | таблица `parsedpage` |

Каждая программа содержит функцию `parse_and_save(url)`, загружает HTML, извлекает `title`, сохраняет результат в таблицу `parsedpage` и выводит результат в консоль.

## Запуск

```bash
python concurrency/sum_threading.py
python concurrency/sum_multiprocessing.py
python concurrency/sum_async.py
python concurrency/parser_threading.py
python concurrency/parser_multiprocessing.py
python concurrency/parser_async.py
```

## Сравнение

| Подход | CPU-bound сумма | I/O-bound парсинг |
| --- | --- | --- |
| threading | подходит плохо из-за GIL | подходит хорошо, пока потоки ждут сеть |
| multiprocessing | подходит хорошо, но дороже по памяти | работает, но обычно избыточен для сети |
| asyncio | не ускоряет чистые вычисления | хорошо масштабируется на сетевых запросах |

| Подход | Время локального запуска, сек |
| --- | --- |
| threading | 0.413284 |
| multiprocessing | 0.690490 |
| asyncio | 0.301212 |
