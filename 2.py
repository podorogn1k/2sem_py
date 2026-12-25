import time
import threading
import random
from concurrent.futures import ThreadPoolExecutor

def im(n):
    file_name = f"file_{n}.txt"
    start = time.perf_counter()
    print("Начало загрузки файла", file_name)
    time.sleep(random.randint(1,5))
    end = time.perf_counter()
    print("Конец загрузки файла", file_name)
    return (file_name, int(end - start))

print("Последовательный запуск")
for i in range(10):
    im(i)
print("Конкурентный запуск")
for j in range(10):
    thread_im = threading.Thread(target=im, args=(j,))
    thread_im.start()
print("Запуск с огр")
with ThreadPoolExecutor(max_workers=3) as executor:
    futures = [executor.submit(im, z) for z in range(10)]
