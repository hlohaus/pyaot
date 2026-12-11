xs = [1, 2, 3, 4, 5]
if (n := len(xs)) > 3:
    print(n)
print([x for x in xs if (y := x * 2) > 4])
a, *b, c = xs
print(a, b, c)
first, *rest = "hello"
print(first, rest)
t = ((1, 2), (3, 4))
print(t, t[0][1])
(p, q), r = (5, 6), 7
print(p, q, r)
ys = [*xs, 6]
print(ys)
print({*[1, 2], 2, 3})
d = {"a": 1}
e = {**d, "b": 2}
print(e)
print((*t[0], 9))
zs = [1, 2, 3, 4]
zs[1:3] = [9, 9, 9]
print(zs)
zs[::2] = [0, 0, 0]
print(zs)
del zs[0]
print(zs)
del zs[1:3]
print(zs)
del d["a"]
print(d)
x = 5
del x
print("deleted")
while (line := "abc"):
    print(line)
    break
