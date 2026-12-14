def add(a, b):
    return a + b


print(list(map(add, [1, 2, 3], [10, 20])))
print(list(map(lambda a, b: a + b, [1, 2, 3], [10, 20])))
print(list(map(pow, [2, 3], [3, 2])))
print(list(map(lambda a, b, c: a + b + c, [1, 2], [10, 20], [100, 200])))
print(list(zip([1, 2], [3, 4], [5, 6])))
for a, b, c in zip([1, 2], [3, 4], [5, 6]):
    print(a, b, c)
print(list(map(str, [1, 2])))
print(list(filter(lambda x: x % 2 == 0, [1, 2, 3, 4])))
print(sum(map(add, [1, 2], [3, 4])))
