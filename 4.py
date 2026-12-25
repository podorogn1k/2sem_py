import threading
import time
from statistics import mean

counter = 0
lock = threading.Lock()


def increment(use_lock):
    global counter
    for i in range(100_000):
        if use_lock:
            with lock:
                value = counter
                if i % 100 == 0:
                    time.sleep(0.00001)
                counter = value + 1
        else:
            value = counter
            if i % 100 == 0:
                time.sleep(0.00001)
            counter = value + 1


def run(use_lock):
    global counter
    counter = 0
    start = time.perf_counter()
    threads = [threading.Thread(target=increment, args=(use_lock,)) for _ in range(5)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    return counter, time.perf_counter() - start


for use_lock in (False, True):
    print("\nС блокировкой" if use_lock else "\nБез блокировки")
    times = []
    for _ in range(3):
        result, elapsed = run(use_lock)
        times.append(elapsed)
        print(f"Счётчик: {result} из 500000, время {elapsed:.4f} с")
        if use_lock:
            assert result == 500_000
    print(f"Среднее время: {mean(times):.4f} с")
print("Lock защищает чтение, прибавление единицы и запись целиком.")
print("При выходе из with блокировка освобождается, даже если было исключение.")
