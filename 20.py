import asyncio
import time
from statistics import mean


async def worker_a(blocking, events):
    events.append("A: начало")
    print(events[-1])
    if blocking:
        time.sleep(3)
    else:
        await asyncio.sleep(3)
    events.append("A: конец")
    print(events[-1])


async def worker_b(blocking, events):
    events.append("B: начало")
    print(events[-1])
    if blocking:
        time.sleep(3)
    else:
        await asyncio.sleep(3)
    events.append("B: конец")
    print(events[-1])


async def main():
    for blocking in (True, False):
        print("\ntime.sleep" if blocking else "\nasyncio.sleep")
        times = []
        for _ in range(3):
            events = []
            start = time.perf_counter()
            await asyncio.gather(worker_a(blocking, events), worker_b(blocking, events))
            elapsed = time.perf_counter() - start
            times.append(elapsed)
            if blocking:
                assert events == ["A: начало", "A: конец", "B: начало", "B: конец"]
            else:
                assert events[:2] == ["A: начало", "B: начало"]
                assert sorted(events[2:]) == ["A: конец", "B: конец"]
            print(f"Общее время: {elapsed:.2f} с")
        print(f"Среднее время: {mean(times):.2f} с")
    print("time.sleep останавливает поток событийного цикла.")
    print("Во время await asyncio.sleep событийный цикл может запустить другую корутину.")


asyncio.run(main())
