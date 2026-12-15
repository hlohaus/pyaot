import _thread
import threading
import time

# _thread: real threads, lock, ident
results = []
lock = _thread.allocate_lock()


def worker(n):
    time.sleep(0.05)
    with lock:
        results.append(n)


ids = [_thread.start_new_thread(worker, (i,))
       for i in range(5)]
print(all(i > 0 for i in ids), _thread.get_ident() > 0,
      _thread.get_native_id() > 0)
time.sleep(0.3)
print(sorted(results), _thread._count())
print(lock.locked(), lock.acquire(False))
lock.release()
try:
    lock.release()
except RuntimeError as e:
    print("RuntimeError", e)
print(_thread.error is RuntimeError,
      _thread.TIMEOUT_MAX > 0)

# threading.Thread / join / enumerate / daemon
out = []


def tworker(n):
    time.sleep(0.05)
    out.append(n)


threads = [threading.Thread(target=tworker, args=(i,),
                             name="w%d" % i)
           for i in range(4)]
print(threads[0].is_alive(), threads[0].name,
      threading.active_count())
for t in threads:
    t.start()
print(threading.active_count() > 1,
      len(threading.enumerate()) > 1)
for t in threads:
    t.join()
print(sorted(out), threads[0].is_alive(),
      threading.active_count())
try:
    threads[0].start()
except RuntimeError as e:
    print("RuntimeError", e)

# Event set from another thread
ev = threading.Event()


def setter():
    time.sleep(0.05)
    ev.set()


threading.Thread(target=setter, daemon=True).start()
print(ev.wait(1.0), ev.is_set())

# threading.local isolation
loc = threading.local()
loc.x = "main"
seen = []


def locworker():
    seen.append(getattr(loc, "x", "none"))
    loc.x = "worker"
    seen.append(loc.x)


t = threading.Thread(target=locworker)
t.start()
t.join()
print(seen, loc.x)

# Timer, Barrier, Semaphore, Condition, RLock
timer_out = []
timer = threading.Timer(0.05, lambda: timer_out.append(1))
timer.start()
timer.join()
print(timer_out)

bar = threading.Barrier(2)


def barworker():
    bar.wait()


t = threading.Thread(target=barworker)
t.start()
print(bar.wait(1.0) >= 0)
t.join()

sem = threading.Semaphore(1)
print(sem.acquire(False), sem.acquire(False))
sem.release()
print(sem.acquire(False))

cond = threading.Condition()
print(cond.acquire(), cond.wait(0.01))
cond.release()

rlock = threading.RLock()
with rlock:
    print(rlock.acquire(), rlock._is_owned())
    rlock.release()

print(threading.current_thread().name,
      threading.main_thread().name)
print(threading.get_ident() > 0,
      threading.get_native_id() > 0)
print(threading.stack_size())
