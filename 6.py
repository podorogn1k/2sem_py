import threading
import time
from contextlib import nullcontext


class BankAccount:
    def __init__(self, balance, use_lock):
        self.balance = balance
        self.lock = threading.Lock() if use_lock else nullcontext()
        self.journal = []
        self.journal_lock = threading.Lock()

    def add_entry(self, operation, amount, change, balance):
        with self.journal_lock:
            self.journal.append((operation, amount, change, balance))

    def deposit(self, amount):
        with self.lock:
            balance = self.balance
            time.sleep(0.002)
            self.balance = balance + amount
            self.add_entry("Пополнение", amount, amount, balance + amount)

    def withdraw(self, amount):
        with self.lock:
            balance = self.balance
            if amount > balance:
                self.add_entry("Отказ", amount, 0, balance)
                return
            time.sleep(0.002)
            self.balance = balance - amount
            self.add_entry("Снятие", amount, -amount, balance - amount)


def run(use_lock):
    initial_balance = 5000
    account = BankAccount(initial_balance, use_lock)
    operations = (
        [(account.deposit, 500)] * 5
        + [(account.withdraw, 700)] * 10
        + [(account.withdraw, 300)] * 5
    )
    barrier = threading.Barrier(len(operations))

    def work(operation, amount):
        barrier.wait()
        operation(amount)

    threads = [threading.Thread(target=work, args=operation) for operation in operations]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    expected = initial_balance
    correct = len(account.journal) == len(operations)
    print(f"Начальный баланс: {initial_balance} руб.")
    for operation, amount, change, balance in account.journal:
        expected += change
        correct = correct and balance == expected and balance >= 0
        print(f"{operation}: {amount} руб., остаток {balance} руб.")
    correct = correct and account.balance == expected
    print(f"Баланс: {account.balance} руб., по журналу: {expected} руб.")
    print("Проверка пройдена:", correct)
    if use_lock:
        assert correct


print("Без блокировки баланса")
run(False)
print("\nС блокировкой баланса")
run(True)
print("Без защиты баланса запись может затереть результат другой операции.")
