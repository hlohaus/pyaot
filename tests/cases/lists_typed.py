words = ["pear", "apple", "fig"]
print(words)
print(words[0], len(words), "fig" in words)
words.append("plum")
words[1] = "apricot"
print(words)
for w in words:
    print(w)
nums = [1.5, 2.0]
print(nums, nums + [3.5], nums * 2)
flags = [True, False]
print(flags)


class Item:
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return "Item(" + self.name + ")"

    def __repr__(self):
        return "Item<" + self.name + ">"


items = [Item("a"), Item("b")]
print(items)
print(items[1].name)
items.append(Item("c"))
for item in items:
    print(item)
empty = []
empty.append("first")
print(empty)
copied = list(words)
copied.extend(["kiwi"])
print(copied, len(words))

print(repr(items[0]), repr("hi"))
