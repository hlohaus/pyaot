class Counter:
    instances = 0

    def __init__(self, start):
        self.value = start
        Counter.instances += 1

    def inc(self, by):
        self.value += by
        return self.value

    def __str__(self):
        return "Counter(" + str(self.value) + ")"


class BoundedCounter(Counter):
    def __init__(self, start, limit):
        super().__init__(start)
        self.limit = limit

    def inc(self, by):
        if self.value + by > self.limit:
            self.value = self.limit
            return self.value
        return super().inc(by)


a = Counter(10)
b = BoundedCounter(0, 5)
print(a, b)
print(a.inc(3), b.inc(10), b.inc(1))
print(Counter.instances, a.instances)
print(isinstance(b, Counter), isinstance(a, BoundedCounter))


def show(c):
    print(c, c.value)


show(a)
show(b)


class Node:
    def __init__(self, value):
        self.value = value
        self.next = None


head = Node(1)
head.next = Node(2)
print(head.value, head.next.value)
