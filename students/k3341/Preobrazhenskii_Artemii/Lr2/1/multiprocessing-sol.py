import multiprocessing as mp
import time

n = 100_000_000
process_count = 8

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
    ranges = split_ranges(n, process_count)

    start_time = time.time()

    with mp.Pool(process_count) as pool:
        sums = pool.starmap(calculate_sum_ranges, ranges)

    end_time = time.time()

    print(calculate_sum(sums))
    print("Time:", end_time - start_time)
