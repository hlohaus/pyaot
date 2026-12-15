class C:
    def __getitem__(self, k):
        return (type(k).__name__, k.start, k.stop, k.step)

    def __setitem__(self, k, v):
        print("set", type(k).__name__, k.start, k.stop, v)


c = C()
print(c[1:3])
print(c[::2])
c[1:3] = 9

x = [1, 2, 3, 4]
print(x[1:3], x[::-1])
