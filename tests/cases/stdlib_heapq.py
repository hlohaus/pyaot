import heapq

h = []
for x in (5, 1, 4, 1, 5, 9, 2, 6):
    heapq.heappush(h, x)
print([heapq.heappop(h) for _ in range(8)])

data = [3, 1, 4, 1, 5, 9, 2]
heapq.heapify(data)
print(data[0], [heapq.heappop(data) for _ in range(len(data))])

h = [1, 3, 5]
heapq.heapify(h)
print(heapq.heapreplace(h, 2), h)
print(heapq.heappushpop(h, 0), heapq.heappushpop(h, 9), h)

words = ["pear", "fig", "banana", "kiwi", "plum"]
print(heapq.nlargest(3, words, key=len))
print(heapq.nsmallest(2, words, key=len))
print(heapq.nlargest(3, range(20)))
print(heapq.nsmallest(3, range(20, 0, -1)))
print(heapq.nlargest(0, [1, 2]), heapq.nsmallest(5, [2, 1]))

print(list(heapq.merge([1, 3, 5], [2, 3, 4], [], [0, 9])))
print(list(heapq.merge(["bb", "d"], ["a", "ccc"], key=len)))
print(list(heapq.merge([9, 5, 1], [8, 2], reverse=True)))

pairs = []
for i, name in enumerate(["b", "a", "b", "a"]):
    heapq.heappush(pairs, (name, i))
print([heapq.heappop(pairs) for _ in range(4)])
