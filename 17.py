import asyncio
import random
import time
from statistics import mean


async def run(delays, limit):
    semaphore = asyncio.Semaphore(limit)
    active = 0
    maximum = 0

    async def process_order(order_id, delay):
        nonlocal active, maximum
        async with semaphore:
            active += 1
            maximum = max(maximum, active)
            print(f"Заказ {order_id} начат, одновременно выполняется: {active}")
            try:
                await asyncio.sleep(delay)
                return order_id
            finally:
                active -= 1
                print(f"Обработка заказа {order_id} закончилась, осталось активных: {active}")

    start = time.perf_counter()
    results = await asyncio.gather(*(process_order(i, delay) for i, delay in enumerate(delays, start=1)))
    elapsed = time.perf_counter() - start
    assert sorted(results) == list(range(1, len(delays) + 1))
    assert active == 0 and maximum == limit
    print(f"Максимум одновременно: {maximum}, время: {elapsed:.2f} с")
    return elapsed


async def main():
    samples = [[random.uniform(1, 4) for _ in range(15)] for _ in range(3)]
    for limit in (1, 3, 5, 15):
        print(f"\nОграничение: {limit}")
        times = []
        for delays in samples:
            times.append(await run(delays, limit))
        print(f"Среднее время при ограничении {limit}: {mean(times):.2f} с")
    print("Семафор пропускает ограниченное число задач. Остальные ждут свободного разрешения.")


asyncio.run(main())
