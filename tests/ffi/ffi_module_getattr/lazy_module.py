existing = "defined"


def __getattr__(name):
    if name == "values":
        return ["one", "two"]
    raise AttributeError(name)
