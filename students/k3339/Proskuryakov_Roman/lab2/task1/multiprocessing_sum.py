from multiprocessing import Pool

from common.bench import Timer

from .core import calculate_sum, parse_args, report_sum, split_range


def main() -> None:
    args = parse_args("Сумма 1..N в несколько процессов")

    ranges = split_range(args.n, args.workers)

    with Timer() as timer:
        with Pool(processes=args.workers) as pool:
            total = sum(pool.starmap(calculate_sum, ranges))

    report_sum("Задача 1 · multiprocessing", args.n, args.workers, total, timer.elapsed)


if __name__ == "__main__":
    main()
