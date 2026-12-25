import asyncio
import random
import time
from statistics import mean


async def process_order(order_id, delay, started, finished):
    started.append(order_id)
    print(f"Начало обработки заказа {order_id}")
    await asyncio.sleep(delay)
    finished.append(order_id)
    return order_id, "Обработан"


async def run(delays, concurrent):
    started = []
    finished = []
    start = time.perf_counter()
    if concurrent:
        results = await asyncio.gather(*(process_order(n, delay, started, finished)
                                         for n, delay in delays.items()))
    else:
        results = []
        for n, delay in delays.items():
            results.append(await process_order(n, delay, started, finished))
    elapsed = time.perf_counter() - start

    assert sorted(started) == sorted(finished) == list(delays)
    assert dict(results) == dict.fromkeys(delays, "Обработан")
    print("Порядок начала:", started)
    print("Порядок завершения:", finished)
    print("Результаты:", results)
    print(f"Общее время: {elapsed:.2f} с")
    return elapsed


async def main():
    samples = [{i: random.uniform(1, 4) for i in range(1, 11)} for _ in range(3)]
    for concurrent in (False, True):
        print("\nКонкурентно" if concurrent else "\nПоследовательно")
        times = []
        for delays in samples:
            times.append(await run(delays, concurrent))
        print(f"Среднее время: {mean(times):.2f} с")
    print("При конкурентном запуске заказ с коротким ожиданием может завершиться раньше.")


asyncio.run(main())
