import errno
import json
import importlib
import importlib.machinery
import importlib.readers
import importlib.simple
import importlib._bootstrap
import importlib._bootstrap_external
import importlib._abc
from importlib.machinery import (
    EXTENSION_SUFFIXES, SOURCE_SUFFIXES, PathFinder,
    FileFinder, SourceFileLoader, all_suffixes)

print(SOURCE_SUFFIXES, ".so" in EXTENSION_SUFFIXES,
      ".py" in all_suffixes(), ".pyc" in all_suffixes())
spec = PathFinder.find_spec("json")
print(spec is not None, spec.name)
print(PathFinder.find_spec("no_such_module_xyz_123"))
print(FileFinder("/tmp").find_spec("json"))
loader = SourceFileLoader("errno", "errno.py")
print(loader.is_package("errno"))
try:
    loader.get_source("errno")
    print("source raises")
except ImportError:
    print("source raises")
print(importlib.machinery.ModuleSpec is not None,
      importlib._bootstrap.ModuleSpec is not None,
      importlib._abc.Loader is not None)
print(importlib._bootstrap_external.SOURCE_SUFFIXES,
      importlib._bootstrap_external.cache_from_source(
          "a/b.py").endswith(".pyc"))
mp = importlib.readers.MultiplexedPath("/tmp", "/usr")
print(mp.name, mp.is_dir(), mp.is_file())
print(importlib.readers.NamespaceReader is not None,
      importlib.readers.FileReader is not None,
      importlib.readers.ZipReader is not None)
print(importlib.simple.ResourceHandle is not None)
try:
    importlib.simple.SimpleReader()
    print("simple stub")
except (NotImplementedError, TypeError):
    print("simple stub")
bspec = importlib.machinery.BuiltinImporter.find_spec("errno")
print(bspec is not None, bspec.name)
