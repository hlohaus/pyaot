import pkg.a
from pkg.sub import b
from pkg import a as a2

print(pkg.a.x, b.y, a2.x)
print(pkg.__name__)
