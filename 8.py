import queue
import threading
import time


def produce(number, orders):
    products = ("Молоко", "Хлеб", "Яблоки", "Сыр", "Чай")
    for i, product in enumerate(products, start=1):
        order_id = (number - 1) * len(products) + i
        orders.put((order_id, product, i))
        print(f"Производитель {number} добавил заказ {order_id}")


def consume(number, orders, processed):
    while True:
        order = orders.get()
        try:
            if order is None:
                return
            order_id, product, quantity = order
            time.sleep(0.05)
            processed.append(order_id)
            print(f"Потребитель {number} обработал заказ {order_id}: {product}, {quantity} шт.")
        finally:
            orders.task_done()


orders = queue.Queue()
processed = []
consumers = [threading.Thread(target=consume, args=(i, orders, processed)) for i in range(1, 4)]
producers = [threading.Thread(target=produce, args=(i, orders)) for i in range(1, 3)]

for thread in consumers + producers:
    thread.start()
for thread in producers:
    thread.join()
for _ in consumers:
    orders.put(None)
orders.join()
for thread in consumers:
    thread.join()

assert sorted(processed) == list(range(1, 11))
print("Все 10 заказов обработаны по одному разу.")
print("Queue синхронизирует добавление и получение заказов между потоками.")
