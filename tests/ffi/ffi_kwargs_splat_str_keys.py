# **data with Any keys must not make **kwargs Any-keyed: the kwargs
# dict is str-keyed and its keys were read as PyAny (crash in setattr).
from typing import Dict


class JsonMixin:
    def __init__(self, **kwargs) -> None:
        for key, value in kwargs.items():
            setattr(self, key, value)

    @classmethod
    def from_dict(cls, data: Dict):
        return cls(**data)


class ProviderInfo(JsonMixin):
    pass


a = ProviderInfo.from_dict({"name": "Demo", "url": "https://x"})
b = ProviderInfo(**{"name": "B"}, model="m1")
print(a.name, a.url, b.name, b.model)
