# Compiled modules are registered in sys.modules, so foreign code
# can find them (and their names) by module name.
import importlib
import sys
import e2epkg

from e2epkg import ORDER, models
from e2epkg.sub.deep import VALUE

print(repr(models.default.name), models.gpt_4o.name, VALUE)
print("e2epkg" in sys.modules, "e2epkg.models" in sys.modules)
mod = importlib.import_module("e2epkg.models")
print(mod.gpt_4o.name)
pkg = importlib.import_module("e2epkg")
print(pkg.models is mod)
e2epkg.models.logging = True
print(e2epkg.models.logging)
print(ORDER)
