import threading
import time

n = 100_000_000
thread_count = 8

def calculate_sum(parts):
    return sum(parts)

def calculate_sum_ranges(start, end):
    return sum(i for i in range(start, end + 1))

def split_ranges(n, count):
    length = n // count
    ranges = []
    start = 1

    for i in range(count):
        end = start + length - 1
        if i == count - 1:
            end = n
        ranges.append((start, end))
        start = end + 1

    return ranges

if __name__ == "__main__":
    ranges = split_ranges(n, thread_count)
    sums = []
    threads = []

    start_time = time.time()

    for start, end in ranges:
        thread = threading.Thread(
            target=lambda s=start, e=end: sums.append(calculate_sum_ranges(s, e))
        )
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    end_time = time.time()

    print(calculate_sum(sums))
    print("Time:", end_time - start_time)
