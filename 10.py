import multiprocessing
from contextlib import closing
import random
import time
from statistics import mean


def process_chunk(data):
    return min(data), max(data), sum(data)


def worker(data, results):
    results.put(process_chunk(data))


def parallel(chunks):
    with closing(multiprocessing.Queue()) as results:
        processes = [multiprocessing.Process(target=worker, args=(chunk, results)) for chunk in chunks]
        for process in processes:
            process.start()
        answers = [results.get(timeout=60) for _ in processes]
        for process in processes:
            process.join()
            assert process.exitcode == 0
    return answers


def combine(results):
    minimums, maximums, sums = zip(*results)
    return min(minimums), max(maximums), sum(sums)


if multiprocessing.current_process().name == "MainProcess":
    data = [random.randint(-1000, 1000) for _ in range(10_000_000)]
    size = (len(data) + 3) // 4
    chunks = [data[i:i + size] for i in range(0, len(data), size)]
    expected = process_chunk(data)
    averages = []
    for name in ("Последовательно", "Параллельно"):
        times = []
        for _ in range(3):
            start = time.perf_counter()
            results = [process_chunk(chunk) for chunk in chunks] if name == "Последовательно" else parallel(chunks)
            answer = combine(results)
            times.append(time.perf_counter() - start)
            assert answer == expected
        average = mean(times)
        averages.append(average)
        print(f"{name}: минимум {answer[0]}, максимум {answer[1]}, сумма {answer[2]}")
        print(f"Среднее время: {average:.4f} с")
    print(f"Ускорение: {averages[0] / averages[1]:.2f} раза")
