import copy

print(copy.copy(42), copy.copy("s"), copy.copy(None))
lst = [1, [2, 3]]
shallow = copy.copy(lst)
print(shallow, shallow is lst, shallow[1] is lst[1])
shallow.append(4)
print(lst, shallow)
d = {"a": [1]}
d_copy = copy.copy(d)
print(d_copy, d_copy is d, d_copy["a"] is d["a"])
print(copy.copy({1, 2}) == {1, 2})
print(copy.copy((1, 2)))
ba = bytearray(b"hi")
ba_copy = copy.copy(ba)
ba_copy.append(33)
print(ba, ba_copy)

nested = {"a": [1, {"b": 2}]}
deep = copy.deepcopy(nested)
deep["a"][1]["b"] = 99
print(nested, deep)

shared = [1, 2]
pair = [shared, shared]
deep_pair = copy.deepcopy(pair)
print(deep_pair, deep_pair[0] is deep_pair[1],
      deep_pair[0] is shared)

cyclic = [1]
cyclic.append(cyclic)
deep_cyclic = copy.deepcopy(cyclic)
print(deep_cyclic[0], deep_cyclic[1] is deep_cyclic,
      deep_cyclic is cyclic)

cyclic_dict = {"n": 1}
cyclic_dict["self"] = cyclic_dict
deep_dict = copy.deepcopy(cyclic_dict)
print(deep_dict["self"] is deep_dict)


class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __repr__(self):
        return f"Point({self.x}, {self.y})"


p = Point(1, [2])
p_copy = copy.copy(p)
print(p_copy, p_copy is p)
p_copy.x = 10
print(p.x, p_copy.x)
p_deep = copy.deepcopy(p)
p_deep.y.append(3)
print(p, p_deep)


class WithCopy:
    def __copy__(self):
        return "copied"

    def __deepcopy__(self, memo):
        return "deepcopied"


print(copy.copy(WithCopy()), copy.deepcopy(WithCopy()))
print(copy.deepcopy((1, [2])))
print(copy.deepcopy({"k": [3]}))
