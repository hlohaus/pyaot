class MyError(Exception):
    pass
class Widget:
    def __init__(self, name, size=1):
        self.name=name; self.size=size
    @classmethod
    def make(cls, name):
        return cls(name, 3)
    def __repr__(self):
        return f"Widget({self.name},{self.size})"
def repeat(error, msg):
    copy = type(error)(msg)
    copy.retry_after = 5
    return copy
e = repeat(MyError("orig"), "copy msg")
print(type(e).__name__, e, e.retry_after)
print(Widget.make("a"))
w=Widget("b",2)
print(type(w)("c", 9))
print(type(1)("42"), type("x")(123))
