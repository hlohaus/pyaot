def gen():
    yield 1
    yield from [2, 3]
    yield 4

g = gen()
print(next(g), next(g))
print(list(g))
print(list(gen()), sum(gen()))

g2 = gen()
print(g2.send(None), g2.send(99))
g2.close()
print(list(g2))

g3 = (x * x for x in range(4))
print(next(g3), list(g3))

g4 = gen()
try:
    g4.throw(ValueError("boom"))
except ValueError as e:
    print("thrown", e)
print(list(g4))
