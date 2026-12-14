import copy
import enum
from enum import (CONTINUOUS, EJECT, KEEP, UNIQUE, Enum, Flag, IntEnum,
                  IntFlag, StrEnum, auto, global_enum, member, nonmember,
                  unique, verify)


class Color(Enum):
    RED = auto()
    GREEN = 2
    BLUE = auto()
    CRIMSON = 1


print(list(Color), len(Color))
print(Color.RED, repr(Color.RED), Color.RED.name, Color.RED.value)
print(Color(1) is Color.RED, Color['CRIMSON'] is Color.RED)
print(Color.__members__)
print(1 in Color, Color.RED in Color, 'RED' in Color)
print(list(reversed(Color)), tuple(Color))
try:
    Color(99)
except ValueError as e:
    print('bad value', e)
try:
    Color['ZZ']
except KeyError as e:
    print('bad name', e)


class Priority(IntEnum):
    LOW = auto()
    HIGH = 5


print(Priority.LOW, repr(Priority.HIGH), Priority.LOW == 1,
      Priority.HIGH + 1, isinstance(Priority.LOW, int),
      hash(Priority.LOW) == hash(1), format(Priority.HIGH, '03d'))


class Label(StrEnum):
    FIRST = auto()
    SECOND = 'two'


print(Label.FIRST, Label.FIRST.value, Label.SECOND == 'two',
      isinstance(Label.FIRST, str), Label.FIRST.upper())


class Perm(Flag):
    READ = auto()
    WRITE = auto()
    EXEC = auto()
    RW = READ | WRITE
    ALIAS_RW = 3


print(list(Perm), Perm.__members__)
combo = Perm.READ | Perm.EXEC
print(combo, combo.name, combo.value, list(combo), len(combo))
print(Perm(3) is Perm.RW, Perm.ALIAS_RW is Perm.RW)
print(Perm.READ in combo, bool(Perm(0)), ~Perm.READ)
try:
    Perm(8)
except ValueError as e:
    print('strict', e)


class IntPerm(IntFlag):
    A = auto()
    B = auto()


print(IntPerm(7), IntPerm(7).value, IntPerm.A | 4, IntPerm.A + 1)


class KeepFlag(Flag, boundary=KEEP):
    A = auto()
    B = auto()


print(KeepFlag(7), KeepFlag(7).value)


class EjectFlag(IntFlag, boundary=EJECT):
    A = auto()
    B = auto()


print(EjectFlag(7), type(EjectFlag(7)))


class WithMissing(Enum):
    A = 1

    @classmethod
    def _missing_(cls, value):
        return cls.A


print(WithMissing(99))


class WithMethods(Enum):
    A = (1, 'one')
    B = (2, 'two')

    def __init__(self, num, label):
        self.num = num
        self.label = label

    def describe(self):
        return f"{self.name}:{self.num}:{self.label}"

    @property
    def double(self):
        return self.num * 2

    @classmethod
    def by_label(cls, label):
        for m in cls:
            if m.label == label:
                return m
        return None


print(WithMethods.A.describe(), WithMethods.B.double)
print(WithMethods.by_label('two'), WithMethods((2, 'two')))


class Mixed(str, Enum):
    A = 'a'
    B = 'b'


print(Mixed.A, Mixed.A == 'a', isinstance(Mixed.A, str), Mixed('b'))


class MixedInt(int, Enum):
    A = 1
    B = 2


print(MixedInt.A, MixedInt.A + 10, isinstance(MixedInt.A, int))


class Xml(int, Enum):
    def __new__(cls, ms, xml):
        self = int.__new__(cls, ms)
        self._value_ = ms
        self.xml = xml
        return self

    A = (1, 'a-xml')
    B = (2, 'b-xml')


print(Xml.A, Xml.A.value, Xml.A.xml, int(Xml.B))


class Tup(tuple, Enum):
    A = (1, 2)
    B = (3, 4)


print(Tup.A, Tup.A.value, Tup.A[0], list(Tup.A),
      isinstance(Tup.A, tuple))


class WithIgnore(Enum):
    _ignore_ = ['tmp']
    tmp = 99
    A = 1
    _priv = 2
    helper = lambda self: self.name + '!'
    B = nonmember(5)
    C = member(3)


print(list(WithIgnore), WithIgnore.B, WithIgnore.A.helper())


@unique
class UniqueOk(Enum):
    A = 1
    B = 2


print(list(UniqueOk))
try:
    @unique
    class UniqueBad(Enum):
        A = 1
        B = 1
except ValueError as e:
    print('unique', e)


@verify(UNIQUE)
class VerifyUnique(Enum):
    A = 1


print(list(VerifyUnique))
try:
    @verify(UNIQUE)
    class VerifyUniqueBad(Enum):
        A = 1
        B = 1
except ValueError as e:
    print('verify unique', e)


@verify(CONTINUOUS)
class Continuous(Enum):
    A = 1
    B = 2


print(list(Continuous))
try:
    @verify(CONTINUOUS)
    class ContinuousBad(Enum):
        A = 1
        B = 3
except ValueError as e:
    print('continuous', e)


@global_enum
class Global(Enum):
    GA = 1
    GB = 2


print(GA, GB, GA is Global.GA)


class Generated(Enum):
    @staticmethod
    def _generate_next_value_(name, start, count, last_values):
        return name.lower() + str(count)

    A = auto()
    B = auto()


print(Generated.A.value, Generated.B.value)


class Seq(Enum):
    A = auto()
    B = 5
    C = auto()
    D = 'x'
    E = auto()


print([(m.name, m.value) for m in Seq])

try:
    class Extends(Color):
        EXTRA = 9
except TypeError as e:
    print('extends', e)


class Empty(Enum):
    pass


class Filled(Empty):
    X = 1


print(list(Filled))

try:
    class Dup(Enum):
        A = 1
        A = 2
except TypeError as e:
    print('dup', e)

try:
    class Reserved(Enum):
        _sunder_ = 1
except ValueError as e:
    print('reserved', e)

# Functional API
E = Enum('E', 'A B C')
print(list(E), E.A, E(2), E['C'], E.__members__)
E2 = Enum('E2', [('X', 5), ('Y', 6)])
print(list(E2), E2.Y.value)
E3 = IntEnum('E3', 'P Q', start=0)
print(E3.P.value, E3.Q, format(E3.Q, '03d'))
print(type(E.A), type(Color.RED), Color, enum.Enum)

x = Color
print(list(x), x(1), x['GREEN'], len(x), 2 in x)
print(copy.copy(Color.RED) is Color.RED,
      copy.deepcopy(Color.RED) is Color.RED)
print(Color.RED.__reduce_ex__(2))
print(format(Color.RED), f"{Color.RED:>10}")
print(hash(Color.RED) == hash(Color.RED), Color.RED != Color.GREEN,
      bool(Color.RED))
