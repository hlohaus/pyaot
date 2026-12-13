from collections import (ChainMap, Counter, OrderedDict, UserDict,
                         UserList, UserString, defaultdict, deque,
                         namedtuple)

od = OrderedDict([("a", 1), ("b", 2), ("c", 3)])
od.move_to_end("a")
print(list(od.items()))
od.move_to_end("c", last=False)
print(list(od.keys()), od.popitem(), od.popitem(last=False))
print(od == OrderedDict([("b", 2)]), od == {"b": 2})
print(repr(OrderedDict([("x", 1)])))

dd = defaultdict(list)
dd["k"].append(1)
dd["k"].append(2)
print(dd["k"], dd["missing"], sorted(dd.keys()))
counts = defaultdict(int)
for word in "a b a".split():
    counts[word] += 1
print(sorted(counts.items()))

counter = Counter("abracadabra")
print(counter.most_common(3), counter["z"], counter.total())
counter.update("aa")
counter.subtract("ab")
print(counter["a"], counter["b"])
print(sorted((Counter(a=3, b=1) + Counter(a=1, c=2)).items()))
print(sorted((Counter(a=3) - Counter(a=5)).items()))
print(sorted(Counter(a=2).elements()))

dq = deque([1, 2, 3], maxlen=3)
dq.append(4)
print(list(dq), dq.maxlen)
dq.appendleft(0)
print(list(dq), dq.pop(), dq.popleft())
dq.rotate(1)
print(list(dq))
dq.extendleft([9, 8])
print(list(dq), dq.index(9), dq.count(8))
print(repr(deque([1], maxlen=2)), deque([1, 2]) == deque([1, 2]))

chain = ChainMap({"a": 1}, {"a": 2, "b": 3})
print(chain["a"], chain["b"], sorted(chain.keys()))
child = chain.new_child({"c": 4})
print(child["c"], child.parents["a"], len(chain))

ud = UserDict(a=1)
ud["b"] = 2
print(sorted(ud.items()), ud.get("z", "none"))
ul = UserList([3, 1])
ul.append(2)
ul.sort()
print(ul.data, ul + [4], len(ul))
us = UserString("hello")
print(us.upper(), us + "!", len(us), us[1])

Point = namedtuple("Point", ["x", "y"], defaults=[0])
p = Point(1)
print(p, p.x, p.y, p._fields, p._asdict())
print(p._replace(y=5), Point._make([3, 4]), tuple(p))
try:
    Point(1, 2, 3)
except TypeError as exc:
    print("TypeError", exc)
