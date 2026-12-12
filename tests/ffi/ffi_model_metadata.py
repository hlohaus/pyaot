import importlib

foreign = importlib.import_module("builtins")


class Provider:
    default_model = "sample"


def describe(provider: type[Provider], model: str | dict):
    model_id = model.get("id") if isinstance(model, dict) else model
    return model_id, model_id == provider.default_model


print(describe(Provider, foreign.dict(id="sample")))
print(describe(Provider, foreign.str("other")))
provider_class = foreign.type("ForeignProvider", (Provider,), {})
print(describe(provider_class, foreign.dict(id="sample")))


def provider_name(provider: type[Provider]):
    return provider.default_model


print(foreign.list(foreign.map(provider_name, [Provider])))
