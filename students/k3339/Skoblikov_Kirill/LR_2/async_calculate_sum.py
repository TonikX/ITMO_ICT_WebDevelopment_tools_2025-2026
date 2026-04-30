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
