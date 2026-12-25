import multiprocessing
from contextlib import closing
import time
from statistics import mean


def calculate(number):
    return sum(i * i for i in range(1, number + 1))


def worker(number, results):
    results.put((number, calculate(number)))


def parallel(numbers):
    with closing(multiprocessing.Queue()) as results:
        processes = [multiprocessing.Process(target=worker, args=(n, results)) for n in numbers]
        for process in processes:
            process.start()
        answers = dict(results.get(timeout=30) for _ in processes)
        for process in processes:
            process.join()
            assert process.exitcode == 0
    return [answers[n] for n in numbers]


if multiprocessing.current_process().name == "MainProcess":
    numbers = [400_000, 500_000, 600_000, 700_000]
    expected = [n * (n + 1) * (2 * n + 1) // 6 for n in numbers]
    for name in ("Последовательно", "Параллельно"):
        times = []
        for _ in range(3):
            start = time.perf_counter()
            results = [calculate(n) for n in numbers] if name == "Последовательно" else parallel(numbers)
            times.append(time.perf_counter() - start)
            assert results == expected
        print(name, list(zip(numbers, results)))
        print(f"Среднее время: {mean(times):.4f} с")
    print("Для небольших задач запуск процессов и обмен данными могут занять больше времени, чем расчёт.")
