import time
import threading

def task_a():
    time.sleep(3)

def task_b():
    time.sleep(5)

print("Начало")
start = time.perf_counter()

task_a()
middle = time.perf_counter()
print("А завершена", int(middle - start))

task_b()
end = time.perf_counter()
print("Б завершена", int(end - middle))

thread_a = threading.Thread(target=task_a)
thread_b = threading.Thread(target=task_b)




print("Начало")
start = time.perf_counter()

thread_a.start()
middle = time.perf_counter()
print("А завершена", int(middle - start))

thread_b.start()
end = time.perf_counter()
print("Б завершена", int(end - middle))