# Class defined before the circular import point is usable as a base
# in the module that imports back.
class Base:
    kind = "base"
    def greet(self):
        return "hello from " + self.kind

import derived

def make():
    return derived.Derived()
