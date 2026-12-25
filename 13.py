import multiprocessing
from contextlib import closing
import random


def calculate(numbers):
    return sum(numbers), sum(numbers) / len(numbers), min(numbers), max(numbers)


def show(numbers, result):
    total, average, minimum, maximum = result
    assert total == sum(numbers) and average == total / 100
    assert minimum == min(numbers) and maximum == max(numbers)
    print(f"Сумма: {total}, среднее: {average:.2f}, минимум: {minimum}, максимум: {maximum}")


def send_pipe(connection):
    with connection:
        generator = random.Random(42)
        numbers = [generator.randint(1, 100) for _ in range(100)]
        connection.send(numbers)
        show(numbers, connection.recv())


def receive_pipe(connection):
    with connection:
        connection.send(calculate(connection.recv()))


def send_queue(requests, responses):
    generator = random.Random(42)
    numbers = [generator.randint(1, 100) for _ in range(100)]
    requests.put(numbers)
    show(numbers, responses.get(timeout=30))


def receive_queue(requests, responses):
    responses.put(calculate(requests.get(timeout=30)))


def wait(processes):
    for process in processes:
        process.join(timeout=30)
        if process.is_alive():
            process.terminate()
            process.join()
            raise RuntimeError("Процесс не завершился")
        assert process.exitcode == 0


if multiprocessing.current_process().name == "MainProcess":
    print("Pipe", flush=True)
    first, second = multiprocessing.Pipe()
    processes = [
        multiprocessing.Process(target=send_pipe, args=(first,)),
        multiprocessing.Process(target=receive_pipe, args=(second,)),
    ]
    for process in processes:
        process.start()
    first.close()
    second.close()
    wait(processes)

    print("\nQueue", flush=True)
    with closing(multiprocessing.Queue()) as requests, closing(multiprocessing.Queue()) as responses:
        processes = [
            multiprocessing.Process(target=send_queue, args=(requests, responses)),
            multiprocessing.Process(target=receive_queue, args=(requests, responses)),
        ]
        for process in processes:
            process.start()
        wait(processes)
    print("Pipe даёт два конца одной двусторонней связи. С Queue удобно завести очередь на каждое направление.")
