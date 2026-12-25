import asyncio


async def worker(number):
    print(f"Задача {number} выполняется")
    try:
        await asyncio.sleep(10)
    except asyncio.CancelledError:
        print(f"Задача {number} отменена")
        raise
    print(f"Задача {number} завершена")
    return number


async def main():
    tasks = []
    for number in range(1, 6):
        tasks.append(asyncio.create_task(worker(number)))
        print(f"Задача {number} создана")

    await asyncio.sleep(3)
    for task in tasks[:2]:
        task.cancel()

    results = []
    for task in tasks:
        try:
            results.append(await task)
        except asyncio.CancelledError:
            pass

    for number, task in enumerate(tasks, start=1):
        print(f"Задача {number}: {'отменена' if task.cancelled() else 'завершена'}")
    assert [task.cancelled() for task in tasks] == [True, True, False, False, False]
    assert results == [3, 4, 5]
    print("cancel() запрашивает отмену. В точке ожидания корутина получает CancelledError.")
    print("После обработки исключение передаётся дальше, чтобы задача получила статус отменённой.")


asyncio.run(main())
