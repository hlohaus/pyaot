# Importing a.b.c imports a and a.b first, with or without __init__.py.
import parent_packages_pkg.sub.a
import parent_packages_pkg.reg.b
from parent_packages_pkg import load
for n in ("B", "A", "C"):
    try:
        p = load(n)
        print(n, p.__name__, p.url, p.hi())
    except ImportError as e:
        print(n, type(e).__name__, e)
import parent_packages_pkg.deep.x.y
from parent_packages_pkg.reg.b import B
print(parent_packages_pkg.deep.x.V, parent_packages_pkg.deep.x.y.W, B.hi())
