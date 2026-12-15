import multiprocessing as mp
from typing import Any


def square(x):
    return x * x


def add(a, b=0):
    return a + b


def put_item(q, value):
    q.put(value)


def increment(value: Any, array: Any):
    with value.get_lock():
        value.value += 1
    array[0] = 9


def send_child(conn):
    conn.send("hello")
    conn.close()


def try_lock(lock, q):
    q.put(lock.acquire(block=False))


class Worker(mp.Process):
    def __init__(self, q):
        super().__init__()
        self.q = q

    def run(self):
        self.q.put("worker")


print(mp.get_start_method(), mp.cpu_count() >= 1)
print(mp.current_process().name)

q = mp.Queue()
p = mp.Process(target=put_item, args=(q, 42))
p.start()
print(q.get(timeout=10))
p.join()
print(p.exitcode, p.is_alive())

worker_q = mp.Queue()
worker = Worker(worker_q)
worker.start()
print(worker_q.get(timeout=10))
worker.join()
print(worker.exitcode)

parent, child = mp.Pipe()
p = mp.Process(target=send_child, args=(child,))
p.start()
print(parent.poll(10), parent.recv())
p.join()
print(p.exitcode)

value = mp.Value("i", 5)
array = mp.Array("i", [1, 2, 3])
p = mp.Process(target=increment, args=(value, array))
p.start()
p.join()
print(value.value, list(array), len(array))
array[1] = 7
print(array[1], array[-1])

lock = mp.Lock()
print(lock.acquire(timeout=1))
lock_q = mp.Queue()
p = mp.Process(target=try_lock, args=(lock, lock_q))
p.start()
print(lock_q.get(timeout=10))
p.join()
lock.release()
print(lock.acquire(block=False))
lock.release()

event = mp.Event()
print(event.is_set(), event.wait(0.01))
p = mp.Process(target=event.set)
p.start()
print(event.wait(10), event.is_set())
p.join()

sem = mp.Semaphore(1)
print(sem.acquire(block=False), sem.acquire(block=False))
sem.release()
print(sem.acquire(block=False))
sem.release()

with mp.Pool(2) as pool:
    print(pool.map(square, [1, 2, 3, 4]))
    print(pool.apply(add, (2,), {"b": 3}))
    print(pool.apply_async(square, (5,)).get(timeout=10))
    print(list(pool.imap(square, [2, 3])))
    print(sorted(pool.imap_unordered(square, [2, 3])))
    print(pool.starmap(add, [(1, 2), (3, 4)]))

try:
    mp.set_start_method("spawn")
except (ValueError, RuntimeError):
    print("spawn rejected")

with mp.Manager() as manager:
    shared = manager.dict()
    shared["x"] = 1
    print(shared["x"], list(shared.keys()), len(shared))
    shared_list = manager.list([1, 2])
    shared_list.append(3)
    print(list(shared_list), len(shared_list))
