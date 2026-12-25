import asyncio
import random
import time
from statistics import mean


async def fetch_data(source_id, delay, failed):
    print(f"Запрос к источнику {source_id}")
    await asyncio.sleep(delay)
    if failed:
        raise RuntimeError(f"Источник {source_id} недоступен")
    return source_id, f"Данные от источника {source_id}"


async def run(sources, limit):
    semaphore = asyncio.Semaphore(limit)
    active = 0
    maximum = 0

    async def fetch(source_id, delay, failed):
        nonlocal active, maximum
        async with semaphore:
            active += 1
            maximum = max(maximum, active)
            try:
                return await fetch_data(source_id, delay, failed)
            finally:
                active -= 1

    start = time.perf_counter()
    results = await asyncio.gather(*(fetch(i, delay, failed) for i, (delay, failed) in sources.items()),
                                   return_exceptions=True)
    elapsed = time.perf_counter() - start
    errors = []
    successful = []
    for source_id, result in zip(sources, results):
        if isinstance(result, Exception):
            errors.append(source_id)
            print(result)
        else:
            assert result[0] == source_id
            successful.append(result)
    assert errors == [i for i, (_, failed) in sources.items() if failed]
    assert len(successful) + len(errors) == len(sources) and maximum <= limit
    print("Получены:", successful)
    print("Источники с ошибками:", errors)
    print(f"Одновременно до {maximum} запросов, всего {elapsed:.2f} с")
    return elapsed


async def main():
    samples = [{i: (random.uniform(1, 5), random.random() < 0.3) for i in range(1, 11)}
               for _ in range(3)]
    for limit in (10, 4):
        print(f"\nЛимит: {limit}")
        times = []
        for sources in samples:
            times.append(await run(sources, limit))
        print(f"Среднее время: {mean(times):.2f} с")


asyncio.run(main())
