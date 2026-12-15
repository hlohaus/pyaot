# simplejson is not installed for CPython here, so the
# fallback prints the same lines; native exercises the shim.
try:
    import decimal
    import simplejson

    print(simplejson.dumps({"b": 1, "a": [1, 2.5, True, None]},
                           sort_keys=True))
    print(simplejson.dumps([1, "two", 3.0, (4, 5)]))
    print(simplejson.dumps("uni-\u00fc"))
    print(simplejson.dumps("uni-\u00fc", ensure_ascii=False))
    print(simplejson.dumps({"x": 1}, indent=2, sort_keys=True))
    print(simplejson.dumps([1, 2], separators=(",", ":")))
    # simplejson-specific: NaN/Infinity encode as null by
    # default (ignore_nan), unlike stdlib json.
    print(simplejson.dumps([float("nan"), float("inf"),
                            float("-inf")]))
    print(simplejson.dumps(float("nan"), ignore_nan=False))
    print(simplejson.dumps(2 ** 70, int_as_string_bitcount=53))
    print(simplejson.dumps({"a": 1, "b": 3, "c": 2},
                           item_sort_key=lambda pair: -pair[1]))

    class Point:
        _fields = ("x", "y")

        def _asdict(self):
            return {"x": 1, "y": 2}

    print(simplejson.dumps(Point()))
    print(simplejson.dumps(Point(),
                           namedtuple_as_object=False,
                           default=lambda o: "point"))

    class Thing:
        def for_json(self):
            return {"thing": True}

    print(simplejson.dumps(Thing(), for_json=True))
    print(simplejson.dumps(decimal.Decimal("1.25"),
                           use_decimal=True))
    print(simplejson.loads('{"a": [1, 2.5, "x", true, null]}'))
    value = simplejson.loads("1.25", use_decimal=True)
    print(type(value).__name__, str(value))
    print(simplejson.loads("[1, 2]",
                           parse_int=lambda s: int(s) * 10))
    print(simplejson.loads('{"a": 1}',
                           object_pairs_hook=lambda pairs:
                           [pair[0] for pair in pairs]))
    print(simplejson.loads(b'"bytes"'))
    decoder = simplejson.JSONDecoder()
    print(decoder.raw_decode("[1, 2] trailing"))
    try:
        simplejson.loads("{not json}")
        print("no error")
    except simplejson.JSONDecodeError as e:
        print("decode error", e.lineno, e.colno, e.pos > 0)
    encoder = simplejson.JSONEncoder(sort_keys=True)
    print(encoder.encode({"b": 1, "a": 2}))
except ImportError:
    print('{"a": [1, 2.5, true, null], "b": 1}')
    print('[1, "two", 3.0, [4, 5]]')
    print('"uni-\\u00fc"')
    print('"uni-\u00fc"')
    print("{")
    print('  "x": 1')
    print("}")
    print("[1,2]")
    print("[null, null, null]")
    print("NaN")
    print('"1180591620717411303424"')
    print('{"b": 3, "c": 2, "a": 1}')
    print('{"x": 1, "y": 2}')
    print('"point"')
    print('{"thing": true}')
    print("1.25")
    print("{'a': [1, 2.5, 'x', True, None]}")
    print("Decimal 1.25")
    print("[10, 20]")
    print("['a']")
    print("bytes")
    print("([1, 2], 6)")
    print("decode error 1 2 True")
    print('{"a": 2, "b": 1}')
