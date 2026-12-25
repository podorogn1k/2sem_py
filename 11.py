import math
import multiprocessing
from contextlib import closing
import time
from concurrent.futures import ProcessPoolExecutor
from queue import Empty
from statistics import mean


def calculate_factorial(number):
    return math.factorial(number)


def worker(number, results):
    try:
        results.put((number, calculate_factorial(number), None))
    except Exception as error:
        results.put((number, None, str(error)))


def separate_processes(numbers):
    with closing(multiprocessing.Queue()) as results:
        processes = [multiprocessing.Process(target=worker, args=(n, results)) for n in numbers]
        for process in processes:
            process.start()
        answers = {}
        errors = []
        try:
            for _ in processes:
                number, result, error = results.get(timeout=30)
                answers[number] = result
                if error is not None:
                    errors.append(f"{number}: {error}")
        except Empty as error:
            raise RuntimeError("Не все процессы вернули результат") from error
        finally:
            for process in processes:
                process.join()
        if errors:
            raise ValueError(", ".join(errors))
    return [answers[n] for n in numbers]


def process_pool(numbers):
    with ProcessPoolExecutor(max_workers=4) as executor:
        return list(executor.map(calculate_factorial, numbers))


if multiprocessing.current_process().name == "MainProcess":
    numbers = list(range(100, 120))
    expected = [math.prod(range(1, n + 1)) for n in numbers]
    variants = [
        ("Последовательно", lambda values: list(map(calculate_factorial, values))),
        ("Отдельные процессы", separate_processes),
        ("Пул из 4 процессов", process_pool),
    ]

    had_error = False
    for name, run in variants:
        try:
            times = []
            for _ in range(3):
                start = time.perf_counter()
                results = run(numbers)
                times.append(time.perf_counter() - start)
                assert results == expected
        except Exception as error:
            print(f"{name}: ошибка {error}")
            had_error = True
            continue

        print(f"\n{name}, среднее время: {mean(times):.4f} с")
        for number, result in zip(numbers, results):
            print(f"{number}! = {result}")
    print("Отдельный запуск создаёт 20 процессов. Пул распределяет те же 20 задач между четырьмя.")
    if had_error:
        raise SystemExit(1)
