import collections, functools, abc

# multiple foreign bases + metaclass + init_subclass + set_name
class Meta(abc.ABCMeta):
    pass
class A(collections.UserDict):
    def __init_subclass__(cls, tag=None, **kw):
        super().__init_subclass__(**kw)
        cls.tag = tag
class B(A, collections.UserList, tag="hi"):
    pass
print(B.tag, issubclass(B, collections.UserDict))

class Desc(object):
    def __set_name__(self, owner, name):
        self.name = name
    def __get__(self, obj, objtype=None):
        return ("desc", self.name)
class WithDesc(collections.UserDict):
    x = Desc()
print(WithDesc().x)

class WithMeta(collections.UserDict, metaclass=Meta):
    pass
print(type(WithMeta).__name__)

# nested foreign class
class Outer(collections.UserDict):
    class Inner(collections.UserList):
        def total(self):
            return sum(self.data)
    def make(self):
        return Outer.Inner([1,2,3]).total()
print(Outer().make(), Outer.Inner([4]).total())

# subclass of foreign subclass, property setter
class Base(collections.UserDict):
    @property
    def val(self):
        return self.data.get("v", 0)
    @val.setter
    def val(self, v):
        self.data["v"] = v * 2
    @val.deleter
    def val(self):
        self.data.pop("v", None)
class Child(Base):
    pass
c = Child()
c.val = 21
print(c.val, isinstance(c, Base))
del c.val
print(c.val)

# conditional foreign class
if True:
    class Cond(collections.UserList):
        def n(self):
            return len(self.data)
else:
    class Cond(collections.UserList):
        def n(self):
            return -1
print(Cond([1,2]).n())

try:
    class TryCls(collections.UserDict):
        pass
except Exception:
    pass
print(TryCls({"a":1})["a"])

# class decorator foreign
def add_marker(cls):
    cls.marker = "yes"
    return cls
@add_marker
class Marked(collections.UserDict):
    pass
print(Marked.marker)

# eval-defined decorator
dec = eval("lambda fn: (lambda *a, **k: fn(*a, **k) + 100)")
@dec
def plus1(x):
    return x + 1
print(plus1(1))

# functools.wraps metadata
def mydec(fn):
    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper
@mydec
def documented(x):
    """Doc string."""
    return x
print(documented.__name__, documented(5))

# name mangling
class Priv(collections.UserDict):
    def __init__(self):
        super().__init__()
        self.__secret = 7
    def reveal(self):
        return self.__secret
p = Priv()
print(p.reveal(), p._Priv__secret)

# abstract foreign
class Shape2(collections.UserDict, abc.ABC):
    @abc.abstractmethod
    def area(self):
        ...
class Sq(Shape2):
    def area(self):
        return 9
print(Sq().area())
try:
    Shape2()
except TypeError as e:
    print("abstract2", "abstract" in str(e))

# __new__ and __class_getitem__
class WithNew(collections.UserDict):
    def __new__(cls, *args, **kwargs):
        obj = super().__new__(cls)
        obj.created = True
        return obj
    def __class_getitem__(cls, item):
        return ("getitem", item)
print(WithNew().created, WithNew[int])

# generator send/throw/close via foreign consumption
class Gen2(collections.UserDict):
    def gen(self):
        try:
            x = yield 1
            yield x + 1
        except ValueError:
            yield 99
        finally:
            print("gen-finally")
g = Gen2().gen()
print(next(g), g.send(10))
g2 = Gen2().gen()
print(next(g2))
print(g2.throw(ValueError))
try:
    next(g2)
except StopIteration:
    print("stopped")
g.close()
import collections, functools
class C(collections.UserDict):
    @functools.lru_cache(maxsize=None)
    @staticmethod
    def a(x):
        return x + 1
    @staticmethod
    @functools.lru_cache(maxsize=None)
    def b(x):
        return x + 2
print(C.a(1), C.b(1))
print(C.a.cache_info())
