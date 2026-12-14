# `import pkg` and `import pkg.debug` in one module both bind pkg (the
# package, not pkg.debug), and a package object exposes its loaded
# submodules as attributes (pkg.version via `from . import version`).
import pkg
from pkg.api import banner

print(banner())
mod = pkg
print(mod.debug.flag, mod.version.utils.current)
