import atexit
import threading

_timer = None
_lock = threading.Lock()
_count = 0


class Box:
    def __init__(self, n):
        self.n = n

    def __bool__(self):
        return self.n != 0


class Bag:
    def __init__(self, items):
        self.items = items

    def __len__(self):
        return len(self.items)


def _close_idle():
    global _timer
    with _lock:
        if _timer is not threading.current_thread() or _count:
            return
        _timer = None


def _schedule():
    global _timer
    if _timer:
        _timer.cancel()
    _timer = threading.Timer(10, _close_idle)
    _timer.daemon = True
    _timer.start()


def _cleanup():
    global _count, _timer
    print("cleanup timer=", _timer, flush=True)
    if _timer:
        _timer.cancel()
        _timer = None
    _count = 0
    print("cleanup done", flush=True)


atexit.register(_cleanup)

box = None
print(bool(box), box or "fallback", flush=True)
box = Box(0)
print(bool(box), flush=True)
box = Box(3)
print(bool(box), flush=True)
bag = None
print(bool(bag), flush=True)
bag = Bag([])
print(bool(bag), flush=True)
bag = Bag([1])
print(bool(bag), flush=True)
print("main done", _timer, flush=True)
