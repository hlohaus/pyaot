VALUE = 40
state = "initial"


def add(a, b):
    return a + b


class Box:
    def __init__(self, item):
        self.item = item

    def __str__(self):
        return "Box(" + self.item + ")"


print("helper loaded")
