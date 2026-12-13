import atexit
import importlib
import importlib.metadata
import ipaddress
import operator


def cleanup():
    print("ffi atexit cleanup")


atexit.register(cleanup)

print(operator.add(2, 3), operator.itemgetter(1)([10, 20]))
print(ipaddress.ip_address("10.0.0.1").is_private)
print(ipaddress.ip_network("10.0.0.0/8").num_addresses)
json_mod = importlib.import_module("json")
print(json_mod.dumps({"a": 1}))
try:
    importlib.metadata.version("missing-xyz-dist")
except importlib.metadata.PackageNotFoundError as e:
    print("PackageNotFoundError", e)
print("main done")
