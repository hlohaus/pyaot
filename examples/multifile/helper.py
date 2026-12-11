GREETING = "hello from helper"
counter = 0


def bump():
    global counter
    counter += 1
    return counter


def square(n):
    return n * n


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def length2(self):
        return self.x * self.x + self.y * self.y

    def __str__(self):
        return "Point(" + str(self.x) + ", " + str(self.y) + ")"
