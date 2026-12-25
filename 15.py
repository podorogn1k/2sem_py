import asyncio
import time
from statistics import mean


async def task_a(start):
    begin = time.perf_counter() - start
    print("task_a: начало")
    await asyncio.sleep(3)
    print("task_a: завершение")
    return begin, time.perf_counter() - start


async def task_b(start):
    begin = time.perf_counter() - start
    print("task_b: начало")
    await asyncio.sleep(5)
    print("task_b: завершение")
    return begin, time.perf_counter() - start


async def run(concurrent):
    start = time.perf_counter()
    if concurrent:
        first, second = await asyncio.gather(task_a(start), task_b(start))
    else:
        first = await task_a(start)
        second = await task_b(start)
    elapsed = time.perf_counter() - start

    assert first[1] - first[0] >= 3 and second[1] - second[0] >= 5
    assert (second[0] < first[1]) == concurrent
    for name, (begin, end) in zip(("task_a", "task_b"), (first, second)):
        offset = " " * round(begin * 4)
        line = "=" * round((end - begin) * 4)
        print(f"{name}: {offset}[{line}] {begin:.2f}–{end:.2f} с")
    print(f"Общее время: {elapsed:.2f} с")
    return elapsed


async def main():
    for concurrent in (False, True):
        print("\nКонкурентно" if concurrent else "\nПоследовательно")
        times = []
        for _ in range(3):
            times.append(await run(concurrent))
        print(f"Среднее время: {mean(times):.2f} с")
    print("Как в задаче 1, ожидания занимают около 8 с по очереди и 5 с с перекрытием.")
    print("При await цикл переключается на другую корутину. Вычисления в этом цикле идут в одном потоке.")


asyncio.run(main())
