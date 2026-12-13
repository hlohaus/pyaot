from concurrent.futures import (CancelledError, Future,
                                ThreadPoolExecutor, as_completed,
                                wait)


def work(n):
    return n * n


with ThreadPoolExecutor(max_workers=4) as executor:
    futures = [executor.submit(work, n) for n in range(5)]
    print([f.result() for f in futures])
    print(sorted(f.result() for f in as_completed(futures)))
    print(list(executor.map(work, [1, 2, 3])))
    bad = executor.submit(lambda: 1 // 0)
    print(type(bad.exception()).__name__)
    done, not_done = wait(futures)
    print(len(done), len(not_done))

future = Future()
seen = []
future.add_done_callback(lambda f: seen.append(f.result()))
future.set_result(42)
print(future.result(), seen, future.done())

cancelled = Future()
print(cancelled.cancel(), cancelled.cancelled())
try:
    cancelled.result()
except CancelledError:
    print("CancelledError")
