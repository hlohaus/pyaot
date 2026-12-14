# f(**expr) with expr a call or other non-name expression binds the
# named parameters from the mapping at runtime (they used to get their
# defaults while the whole mapping landed in **kwargs).
def filter_none(**kwargs):
    return {k: v for k, v in kwargs.items() if v is not None}


def create(messages, model=None, stream=False, **kwargs):
    return f"{messages} {model} {stream} {sorted(kwargs)}"


print(create(**filter_none(messages=["hi"], model="m", stream=None, extra=1)))
data = {"messages": ["a"], "model": "x", "other": 2}
print(create(**data))
print(create(**{"messages": ["lit"], "model": "y"}))
print(create(**dict(data, model="z")))
