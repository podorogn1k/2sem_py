import threading
import time

counter = 0


def increment(delay):
    global counter
    for i in range(100_000):
        value = counter
        if delay and i % 100 == 0:
            time.sleep(0.00001)
        counter = value + 1


for delay in (False, True):
    print("\nС задержкой" if delay else "\nБез задержки")
    for attempt in range(1, 4):
        counter = 0
        start = time.perf_counter()
        threads = [threading.Thread(target=increment, args=(delay,)) for _ in range(5)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        print(f"Попытка {attempt}: {counter}, ожидалось 500000, "
              f"потеряно {500_000 - counter}, время {time.perf_counter() - start:.4f} с")
print("Критическая секция: чтение счётчика, прибавление единицы и запись.")
print("Если два потока прочитают одно число, одна запись может затереть другую.")
