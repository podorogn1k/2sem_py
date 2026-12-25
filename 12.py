import multiprocessing
import time
from concurrent.futures import ProcessPoolExecutor
from statistics import mean


def simulate(city):
    number, population, infected = city

    for step in range(1000):
        if infected > 0 and infected < population and (step + number) % 4 == 0:
            infected += 1
    return number, infected


def measure(cities, executor=None):
    times = []
    for _ in range(3):
        start = time.perf_counter()
        if executor is None:
            results = list(map(simulate, cities))
        else:
            results = list(executor.map(simulate, cities, chunksize=16))
        times.append(time.perf_counter() - start)
    return results, mean(times)


if multiprocessing.current_process().name == "MainProcess":
    previous = None
    with ProcessPoolExecutor(max_workers=4) as executor:

        list(executor.map(simulate, [(i, 1000, 1) for i in range(4)]))
        for count in (8, 80, 800):
            cities = [(i, 500 + i % 200, 1 + i % 20) for i in range(1, count + 1)]
            sequential, sequential_time = measure(cities)
            parallel, parallel_time = measure(cities, executor)
            assert sequential == parallel
            assert sequential == [(number, min(population, infected + 250))
                                  for number, population, infected in cities]
            print(f"Пунктов: {count}, последовательно: {sequential_time:.5f} с, "
                  f"параллельно: {parallel_time:.5f} с")
            if count == 8:
                for number, infected in parallel:
                    print(f"Пункт {number}: итоговое число заражённых {infected}")
            if previous is not None:
                print(f"Изменение времени: {sequential_time / previous[0]:.2f} раза "
                      f"последовательно, {parallel_time / previous[1]:.2f} раза параллельно")
            previous = (sequential_time, parallel_time)
