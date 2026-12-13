import importlib
import importlib.metadata
import importlib.resources
import importlib.util
import types

import helper
import pkg.sub

print(helper.VALUE, pkg.sub.VALUE)

mod = importlib.import_module("helper")
print(mod.__name__, mod.__package__, mod.VALUE)
print(mod.greet("bob"))
print(mod.Thing(7).x)
print(isinstance(mod, types.ModuleType))
print(mod is importlib.import_module("helper"))
print(mod.__doc__)

sub = importlib.import_module("pkg.sub")
print(sub.__name__, sub.__package__, sub.VALUE)
print(importlib.import_module(".sub", "pkg").VALUE)
pkg_mod = importlib.import_module("pkg")
print(pkg_mod.NAME, hasattr(pkg_mod, "__path__"))

json_mod = importlib.import_module("json")
print(json_mod.dumps({"a": 1}))
math_mod = importlib.import_module("math")
print(math_mod.sqrt(16.0), math_mod.pi > 3.14)
functools_mod = importlib.import_module("functools")
print(functools_mod.partial(lambda a, b: a + b, 1)(2))

try:
    importlib.import_module("missing_xyz_module")
except ModuleNotFoundError as e:
    print("ModuleNotFoundError", e)
try:
    importlib.import_module(".sub")
except TypeError as e:
    print("TypeError", e)
try:
    importlib.import_module("..sub", "pkg")
except ImportError as e:
    print("ImportError", e)

spec = importlib.util.find_spec("helper")
print(spec.name, spec.parent, spec.origin is not None)
spec = importlib.util.find_spec("pkg")
print(spec.name, spec.submodule_search_locations is not None)
print(importlib.util.find_spec("missing_xyz_module"))
try:
    importlib.util.find_spec("missing_xyz_module.sub")
except ModuleNotFoundError as e:
    print("ModuleNotFoundError", e)
print(importlib.util.resolve_name(".sub", "pkg"))

file_spec = importlib.util.spec_from_file_location(
    "helper", spec.origin if spec else None)
print(file_spec.name, file_spec.loader is not None)
empty = importlib.util.module_from_spec(file_spec)
print(empty.__name__, isinstance(empty, types.ModuleType))

mod.VALUE = 99
print(mod.VALUE)
importlib.reload(mod)
print(mod.VALUE)
importlib.invalidate_caches()
print("caches invalidated")

try:
    importlib.metadata.version("missing-xyz-dist")
except importlib.metadata.PackageNotFoundError as e:
    print("PackageNotFoundError", e)
points = importlib.metadata.entry_points(
    group="missing_xyz_group")
print(len(list(points)))
entry = importlib.metadata.EntryPoint(
    "greet", "helper:greet", "console_scripts")
print(entry.name, entry.module, entry.attr, entry.group)
print(entry.load()("alice"))

data = importlib.resources.files("pkg").joinpath("data.txt")
print(data.read_text().strip())
print(data.is_file(), data.name)
print(importlib.resources.read_text("pkg", "data.txt").strip())
print(importlib.resources.is_resource("pkg", "data.txt"))
print("data.txt" in list(importlib.resources.contents("pkg")))
