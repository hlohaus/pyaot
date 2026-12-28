def call(f, *a):
    f(*a)


def one(f, x):
    f(x)


def go(name, fn):
    try:
        fn()
    except Exception as e:
        print(name, type(e).__name__, e)


def main():
    a = []
    go("lambda", lambda: a.append(1))
    m = a.append
    m(2)
    print(a)
    one(a.append, 3)
    print(a)
    call(a.append, 4)
    print(a)
    s = set()
    one(s.add, 1)
    print(s)
    d = {"x": 1}
    print(list(map(d.get, ["x", "y"])))
    words = []
    for f, x in ((words.append, "w"),):
        f(x)
    print(words)


main()
