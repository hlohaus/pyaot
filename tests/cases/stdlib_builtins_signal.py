import builtins
import json
import signal

builtins.print("hello", builtins.len([1, 2, 3]),
               builtins.int("42"), builtins.str(7))
print(builtins.sorted([3, 1, 2]), builtins.sum([1, 2]),
      builtins.max(1, 9), builtins.abs(-5))
print(builtins.isinstance(1, int), builtins.callable(len))
m = builtins.__import__("json")
print(m.dumps({"a": 1}))
try:
    raise builtins.ValueError("bad")
except ValueError as e:
    print("caught", e)

print(signal.SIGTERM, signal.SIGINT, signal.SIGKILL)


def handler(signum, frame):
    print("handled", signum)


signal.signal(signal.SIGUSR1, handler)
print(signal.getsignal(signal.SIGUSR1) == handler)
signal.raise_signal(signal.SIGUSR1)
signal.signal(signal.SIGUSR1, signal.SIG_IGN)
signal.raise_signal(signal.SIGUSR1)
print("ignored ok")
signal.signal(signal.SIGUSR1, signal.SIG_DFL)
try:
    signal.signal(signal.SIGKILL, handler)
except OSError:
    print("kill error")
print(signal.strsignal(signal.SIGTERM))
