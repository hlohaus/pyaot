import importlib
from typing import Any
NAMES: dict[str, str] = {"A": "sub.a", "B": "reg.b", "C": "sub.missing", "Z": "sub.z"}
def load(name: str) -> Any:
    module = importlib.import_module(f"{__name__}.{NAMES[name]}")
    return getattr(module, name)
