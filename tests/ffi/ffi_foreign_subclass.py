import collections, functools

class MyDict(collections.UserDict):
    kind = "mydict"
    def __init__(self, data=None, tag="x"):
        super().__init__(data or {})
        self.tag = tag
    def __repr__(self):
        return f"MyDict({self.data!r}, tag={self.tag!r})"
    def get_or(self, key, default=None):
        return self.data.get(key, default)
    @property
    def size(self):
        return len(self.data)
    @staticmethod
    def make():
        return MyDict({"a": 1})
    @classmethod
    def kind_of(cls):
        return cls.kind

d = MyDict({"a": 1, "b": 2}, tag="t")
print(d, d["a"], d.size, d.get_or("z", 9), isinstance(d, collections.UserDict), isinstance(d, MyDict))
print(MyDict.make(), MyDict.kind_of(), MyDict.kind)
d["c"] = 3
print(sorted(d.keys()), len(d))
print(issubclass(MyDict, collections.UserDict))
