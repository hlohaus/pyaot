import json

for data in [b'{"a": 1}', b' {"a": [1, 2]} ', bytearray(b'{"b": "x"}')]:
    try:
        print(json.loads(data))
    except Exception as e:
        print(type(e).__name__, e)
