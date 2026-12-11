from __future__ import annotations
from typing import Optional, List, Dict

def greet(name: str, punct: str = "!", times: int = 1) -> str:
    return (name + punct) * times

def total(*nums: int, scale: int = 1, **extra: int) -> int:
    s = 0
    for n in nums:
        s += n
    for k, v in extra.items():
        s += v
    return s * scale

def collect(item: str, bag: list[str] = []) -> list[str]:
    bag.append(item)
    return bag

class Box:
    def __init__(self, value: int = 10, label: str = "box"):
        self.value = value
        self.label = label
    @staticmethod
    def make(v: int) -> int:
        return v * 2
    @property
    def doubled(self) -> int:
        return self.value * 2
    def __str__(self) -> str:
        return f"{self.label}={self.value}"

print(greet("hi"))
print(greet("hi", times=3))
print(greet(name="yo", punct="?"))
print(total(1, 2, 3))
print(total(1, 2, scale=10, bonus=5))
print(total(*[4, 5], **{"x": 1}))
print(collect("a"))
print(collect("b"))
b = Box(label="crate")
print(b, b.doubled, Box.make(21), b.make(3))
c = Box(5)
print(c, c.doubled)
