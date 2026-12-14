import sub
from pkg import models

for name in ["default", "gpt_4o", "plain", "text", "items",
             "mapping", "func", "Thing", "missing"]:
    print(name, hasattr(sub, name))
print(getattr(sub, "gpt_4o").name)
print(getattr(sub, "missing", "fallback"))
print(sub.dynamic)
print(hasattr(models, "gpt_4o"), models.gpt_4o.name)
print(getattr(models, "default").name == "")
alias = sub
print(alias is sub, alias.plain)
sub.injected = 99
print(sub.injected, getattr(sub, "injected"))
print(sub.__name__, models.__name__)
