"""Helper module for importlib tests."""

VALUE = 42


def greet(name):
    return "hi " + name


class Thing:
    def __init__(self, x):
        self.x = x
