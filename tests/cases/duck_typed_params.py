from typing import Any


class Mixin:
    default_model = "auto"
    models_count = {}


class P(Mixin):
    pass


def load() -> Any:
    return P


def f(provider: Mixin):
    return provider.default_model


print(f(load()))


def g(model: str):
    return model.get("id") if isinstance(model, dict) else model


def load2() -> Any:
    return {"id": "x"}


print(g(load2()))
print(g("y"))
