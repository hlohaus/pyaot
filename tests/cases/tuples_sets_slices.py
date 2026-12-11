pair = (1, "one")
print(pair, pair[0], pair[1], len(pair))
a, b = pair
print(a, b)
x, y = 3, 4
x, y = y, x
print(x, y)
print((5,))
print(())
s = {3, 1, 2, 1}
print(len(s), 2 in s, 9 in s)
print(s == {1, 2, 3})
t = {1, 2} | {2, 3}
print(len(t), t == {1, 2, 3})
print({1, 2, 3} & {2, 3, 4} == {2, 3})
print({1, 2, 3} - {2} == {1, 3})
print({1, 2} <= {1, 2, 3}, {1, 2} < {1, 2, 3})
words = ["a", "b", "c", "d"]
print(words[1:3], words[:2], words[2:], words[::-1], words[::2])
print("hello"[1:4], "hello"[::-1], "hello"[:2])
print(6 & 3, 6 | 3, 6 ^ 3, 1 << 4, 256 >> 2, ~5)
total = 0
for n in (10, 20, 30):
    total += n
print(total)
print(list("abc"), set([1, 1, 2]) == {1, 2})
