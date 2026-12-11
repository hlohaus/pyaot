# Function-level imports: module initializes at call time.
def load_json():
    import json
    from math import sqrt
    return sqrt(81.0) + len(json.dumps({"k": 1}))

print(load_json())
print(load_json())

def sep():
    import os
    return os.sep

print(sep())

def encode():
    from base64 import b64encode
    return b64encode(b"hi").decode()

print(encode())

class Loader:
    def load(self):
        import json
        return json.dumps({"m": 2})

print(Loader().load())
