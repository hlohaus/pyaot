import importlib
import inspect
from inspect import signature

collections = importlib.import_module("collections")
method = collections.UserDict.update
print("self" in signature(method).parameters)
print("other" in inspect.signature(method).parameters)
print(inspect.isclass(collections.UserDict))
