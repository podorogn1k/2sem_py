import threading
import time
from contextlib import nullcontext


class BankAccount:
    def __init__(self, balance, use_lock):
        self.balance = balance
        self.lock = threading.Lock() if use_lock else nullcontext()

    def withdraw(self, amount):
        with self.lock:
            if amount > self.balance:
                print(f"Снятие {amount} руб. отклонено")
                return False
            time.sleep(0.002)
            self.balance -= amount
            print(f"Снято {amount} руб., остаток {self.balance} руб.")
            return True


def run(use_lock):
    account = BankAccount(10_000, use_lock)
    results = [False] * 20
    barrier = threading.Barrier(len(results))

    def withdraw(index):
        barrier.wait()
        results[index] = account.withdraw(1000)

    threads = [threading.Thread(target=withdraw, args=(i,)) for i in range(20)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    successful = sum(results)
    expected = 10_000 - successful * 1000
    correct = account.balance >= 0 and account.balance == expected
    print(f"Начальный баланс: 10000 руб., успешных: {successful}, "
          f"отклонённых: {20 - successful}, итог: {account.balance} руб.")
    print("Проверка пройдена:", correct)
    if use_lock:
        assert correct and successful == 10


print("Без блокировки")
run(False)
print("\nС блокировкой")
run(True)
