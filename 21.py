import asyncio
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from statistics import mean


def work(number, start):
    begin = time.perf_counter() - start
    time.sleep(2)
    return number, begin, time.perf_counter() - start


async def async_work(number, start):
    begin = time.perf_counter() - start
    await asyncio.sleep(2)
    return number, begin, time.perf_counter() - start


async def gather(numbers, start):
    return await asyncio.gather(*(async_work(number, start) for number in numbers))


def threaded(numbers, start):
    results = [None] * len(numbers)

    def save(index, number):
        results[index] = work(number, start)

    threads = [threading.Thread(target=save, args=(i, number)) for i, number in enumerate(numbers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results


def pooled(numbers, start):
    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(work, number, start) for number in numbers]
        return [future.result() for future in futures]


def show(results):
    for number, begin, end in results:
        offset = " " * round(begin * 3)
        bar = "=" * round((end - begin) * 3)
        print(f"Задача {number:2}: {offset}[{bar}] {begin:.2f}–{end:.2f} с")


numbers = list(range(1, 11))
variants = [
    ("Последовательно", lambda values, start: [work(i, start) for i in values]),
    ("threading", threaded),
    ("ThreadPoolExecutor", pooled),
    ("asyncio", lambda values, start: asyncio.run(gather(values, start))),
]
table = []
for name, run in variants:
    times = []
    print(f"\n{name}")
    for attempt in range(1, 4):
        start = time.perf_counter()
        results = run(numbers, start)
        elapsed = time.perf_counter() - start
        times.append(elapsed)
        assert [number for number, _, _ in results] == numbers
        assert all(0 <= begin < end <= elapsed for _, begin, end in results)
        print(f"Запуск {attempt}, общее время: {elapsed:.2f} с")
        show(results)
    table.append((name, mean(times)))

print("\nСпособ выполнения  | Среднее время")
for name, seconds in table:
    print(f"{name:18} | {seconds:.2f} с")
print("Последовательный запуск подходит для задач, которые нужно выполнять по очереди.")
print("Потоки подходят для блокирующих операций ввода-вывода. Пул управляет числом рабочих потоков.")
print("asyncio подходит для одновременного ожидания при наличии асинхронных операций.")
