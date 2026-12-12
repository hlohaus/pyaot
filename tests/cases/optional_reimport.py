try:
    import json
    HAS_JSON = True
except ImportError:
    HAS_JSON = False


class Session:
    def dump(self, value):
        import json
        return json.dumps(value)


def load(text):
    import json
    return json.loads(text)


print(Session().dump({"a": 1}), load("[1, 2]"), HAS_JSON)
