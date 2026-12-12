import g4f
from g4f.Provider import __providers__
from g4f import models
print("version", g4f.__version__)
print("providers", len(__providers__))
names = sorted([p.__name__ for p in __providers__])
print("first", names[:5])
print("default model", models.default.name)
print("gpt-4o", models.gpt_4o.name if hasattr(models, "gpt_4o") else "none")
