# Self-shadowing base class (g4f/client/stubs.py pattern):
# class BaseModel(BaseModel) bases on the imported/fallback
# BaseModel, then subclasses use the shadow.
try:
    from pydantic import BaseModel
except ImportError:
    class BaseModel:
        pass


class BaseModel(BaseModel):
    @classmethod
    def model_construct(cls, **data):
        if hasattr(super(), "model_construct"):
            return super().model_construct(**data)
        obj = cls.__new__(cls)
        for k, v in data.items():
            setattr(obj, k, v)
        return obj


class User(BaseModel):
    name: str = ""
    age: int = 0


u = User.model_construct(name="kevin", age=3)
print(u.name, u.age)
print(isinstance(u, BaseModel))

# Fallback variant: import unavailable, shadow bases on the
# except-branch class.
try:
    from pyaot_nonexistent_pkg import Widget
except ImportError:
    class Widget:
        kind = "fallback"


class Widget(Widget):
    extra = 1


w = Widget()
print(w.kind, w.extra, isinstance(w, Widget))
