import atexit
import sys


def first():
    print("first registered, runs last")


def second(message, punct="!"):
    print(message + punct)


def bad():
    raise ValueError("boom")


def never():
    print("never runs")


atexit.register(first)
atexit.register(second, "second registered, runs first")
atexit.register(bad)
atexit.register(never)
atexit.unregister(never)


@atexit.register
def decorated():
    print("decorated runs first")


print("main body")
sys.exit(0)
print("unreachable")
