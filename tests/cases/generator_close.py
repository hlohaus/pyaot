"""A generator nobody else holds is closed when its loop breaks or
next() is done with it; one that is still referenced stays usable."""


def count(n):
    try:
        for i in range(n):
            yield i
    finally:
        print("closed")


class Box:
    def items(self):
        try:
            yield 1
            yield 2
        finally:
            print("box closed")

    def keep(self):
        self.gen = count(4)
        return self.gen


def leave(n):
    for x in count(n):
        if x == 1:
            return "left " + str(x)
    return "ran through"


def nested():
    for a in count(2):
        for b in count(2):
            return a + b


def lazy():
    for x in count(3):
        yield x
        if x:
            return


def main():
    print(leave(3), leave(1), nested(), list(lazy()))
    print(next(x for x in range(5) if x == 2))
    print(next((d for d in [{"a": 1}, {"a": 2}] if d["a"] == 2), None))
    print(next((d for d in [{"a": 1}] if d["a"] == 2), None))
    print(next(count(3)))
    for x in count(5):
        if x == 1:
            break
    print("after break")
    for x in count(2):
        pass
    else:
        print("else")
    for x in Box().items():
        break
    held = count(4)
    for x in held:
        break
    print("still usable", next(held))
    held.close()
    box = Box()
    for x in box.keep():
        break
    print("kept", next(box.gen))
    box.gen.close()
    for a in count(2):
        for b in count(3):
            if b:
                break
    try:
        next(x for x in range(3) if x > 5)
    except StopIteration:
        print("StopIteration")


main()
