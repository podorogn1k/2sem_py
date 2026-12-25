import asyncio
import multiprocessing
from contextlib import closing
import threading
import time
from statistics import mean


def calculate(number):
    total = 0
    for _ in range(6):
        for i in range(1, number + 1):
            square = i * i
            total += square + square * i
    return total


def threaded(numbers):
    results = [None] * len(numbers)

    def save(index, number):
        results[index] = calculate(number)

    threads = [threading.Thread(target=save, args=(i, number)) for i, number in enumerate(numbers)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return results


def worker(number, results):
    results.put((number, calculate(number)))


def parallel(numbers):
    with closing(multiprocessing.Queue()) as results:
        processes = [multiprocessing.Process(target=worker, args=(n, results)) for n in numbers]
        for process in processes:
            process.start()
        answers = dict(results.get(timeout=60) for _ in processes)
        for process in processes:
            process.join()
            assert process.exitcode == 0
    return [answers[n] for n in numbers]


async def async_calculate(number):
    return calculate(number)


async def gather(numbers):
    return await asyncio.gather(*(async_calculate(number) for number in numbers))


if multiprocessing.current_process().name == "MainProcess":
    numbers = [700_000, 800_000, 900_000, 1_000_000]
    expected = [6 * (n * (n + 1) * (2 * n + 1) // 6 + (n * (n + 1) // 2) ** 2)
                for n in numbers]
    variants = [
        ("Последовательно", lambda values: list(map(calculate, values))),
        ("threading", threaded),
        ("multiprocessing", parallel),
        ("asyncio", lambda values: asyncio.run(gather(values))),
    ]
    baseline = None
    for name, run in variants:
        times = []
        for _ in range(3):
            start = time.perf_counter()
            results = run(numbers)
            times.append(time.perf_counter() - start)
            assert results == expected
        average = mean(times)
        if baseline is None:
            baseline = average
        print(f"{name}: {average:.3f} с, ускорение {baseline / average:.2f}, результаты {results}")

    print("Для больших CPU-bound задач процессы могут задействовать несколько ядер.")
    print("В CPython с GIL Python-код потоков по очереди получает доступ к интерпретатору.")
    print("Потоки и asyncio особенно полезны для I/O-bound задач, где много ожидания.")
