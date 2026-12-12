import importlib

builtins = importlib.import_module("builtins")
raw = builtins.bytes([65, 200])
data = bytearray()
data.append(raw[0])
data.insert(1, raw[1])
print(bytes(data))

parts = []
parts.append(builtins.bytes([65, 66]))
parts.append(builtins.bytes([67]))
print(b"-".join(parts))

separator = builtins.str("/")
prefix = "/cache" + separator
print("/cache/home.html".startswith(prefix))
