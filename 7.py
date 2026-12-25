import threading


class BankAccount:
    def __init__(self, balance, lock):
        self.balance = balance
        self.lock = lock

    def get_balance(self):
        with self.lock:
            return self.balance

    def withdraw(self, amount):
        with self.lock:
            if amount > self.balance:
                return False
            self.balance -= amount
            return True

    def withdraw_with_report(self, amount):
        with self.lock:
            success = self.withdraw(amount)
            balance = self.get_balance()
            print(f"Сумма: {amount} руб., успех: {success}, остаток: {balance} руб.")
            return success, balance


print("RLock")
account = BankAccount(1000, threading.RLock())
result = account.withdraw_with_report(400)
assert result == (True, 600)

print("\nLock")
account = BankAccount(1000, threading.Lock())
thread = threading.Thread(target=account.withdraw_with_report, args=(400,), daemon=True)
thread.start()
thread.join(timeout=0.5)
assert thread.is_alive()
print("Поток завис на повторном захвате занятого им Lock.")
print("RLock позволяет потоку захватить ту же блокировку повторно.")
