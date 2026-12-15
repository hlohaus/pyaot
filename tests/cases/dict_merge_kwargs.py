def filter_none(**kwargs):
    return {k: v for k, v in kwargs.items() if v is not None}


def dump():
    return {"model": "m", "provider": "url",
            "messages": [{"role": "user", "content": "hi"}],
            "stream": False}


class Completions:
    def create(self, messages, model="", provider=None,
               stream=False, **kwargs):
        print("create", messages, model, provider, stream,
              sorted(kwargs.keys()))
        return "ok"


merged = {"model": "", "provider": None, **dump(),
          **{"provider": "p"}}
print(merged["model"], merged["provider"], merged["messages"],
      merged["stream"])
filtered = filter_none(**merged, ignored=[])
print(filtered["model"], filtered["provider"],
      filtered["messages"], filtered["ignored"])
filtered2 = filter_none(
    **{"model": "", "provider": None, **dump(),
       **{"provider": "p"}}, ignored=[])
print(filtered2["model"], filtered2["provider"],
      filtered2["messages"])
print(Completions().create(**filtered2))
d = {"a": 1}
d.update({"a": 2})
print(d)
print({"a": 1} | {"a": 2})
