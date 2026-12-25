import multiprocessing
import time
from contextlib import closing, nullcontext


def withdraw(balance, results, start, use_lock):
    lock = balance.get_lock() if use_lock else nullcontext()
    successful = 0
    start.wait()
    for _ in range(100):
        with lock:
            current = balance.value
            if current >= 100:
                time.sleep(0.00005)
                balance.value = current - 100
                successful += 1
    results.put(successful)


def run(use_lock):
    initial = 100_000
    balance = multiprocessing.Value("i", initial, lock=use_lock)
    start = multiprocessing.Barrier(10)
    with closing(multiprocessing.Queue()) as results:
        processes = [multiprocessing.Process(target=withdraw, args=(balance, results, start, use_lock))
                     for _ in range(10)]
        for process in processes:
            process.start()
        successful = sum(results.get(timeout=30) for _ in processes)
        for process in processes:
            process.join()
            assert process.exitcode == 0

    expected = initial - successful * 100
    correct = balance.value == expected and balance.value >= 0
    print(f"Успешных: {successful}, отклонённых: {1000 - successful}, "
          f"баланс: {balance.value}, ожидаемый: {expected}")
    print("Проверка пройдена:", correct)
    if use_lock:
        assert correct and successful == 1000

if multiprocessing.current_process().name == "MainProcess":
    print("С блокировкой")
    run(True)
    print("\nБез блокировки")
    run(False)
    print("Без блокировки процессы могут прочитать один остаток и записать одинаковое новое значение.")
