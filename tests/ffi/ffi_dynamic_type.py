# Regression: g4f dynamic provider creation
#   CustomProvider = type(name, (OpenaiTemplate,), class_attrs)
class OpenaiTemplate:
    model = "base"
    url = "https://base.example"

    def __init__(self, api_key: str = ""):
        self.api_key = api_key

    def create(self) -> str:
        return "base:" + self.api_key + ":" + self.url

    def describe(self) -> str:
        return "describe:" + self.model

    @classmethod
    def label(cls) -> str:
        return cls.__name__


name = "CustomProvider"
class_attrs = {"model": "custom", "extra": 42,
               "url": "https://custom.example"}
CustomProvider = type(name, (OpenaiTemplate,), class_attrs)
print(CustomProvider)
print(CustomProvider.__name__, CustomProvider.__module__)
print(CustomProvider.model, CustomProvider.extra)
obj = CustomProvider(api_key="k")
print(obj.create(), obj.model, obj.extra, obj.describe())
print(isinstance(obj, OpenaiTemplate),
      isinstance(obj, CustomProvider))
print(issubclass(CustomProvider, OpenaiTemplate),
      issubclass(OpenaiTemplate, CustomProvider))
print(CustomProvider.label(), obj.label())


def describe(self) -> str:
    return "custom-describe:" + self.model


def greet(self) -> str:
    return "hello " + self.describe()


WithMethods = type("WithMethods", (OpenaiTemplate,),
                   {"model": "wm", "describe": describe,
                    "greet": greet})
wm = WithMethods()
print(wm.describe(), wm.greet(), WithMethods.model)
Sub = type("Sub", (CustomProvider,), {"model": "sub"})
sub = Sub(api_key="s")
print(sub.create(), sub.model, isinstance(sub, CustomProvider),
      issubclass(Sub, CustomProvider))
CustomProvider.model = "mutated"
print(obj.model, CustomProvider.model)
Plain = type("Plain", (), {"value": 7})
plain = Plain()
print(plain.value, isinstance(plain, Plain), Plain.__bases__)
