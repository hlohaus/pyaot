# from a.b.c import x initializes a, then a.b, then a.b.c;
# module-attribute chains resolve to compiled modules.
from e2epkg import models
from e2epkg.sub.deep import VALUE
from e2epkg import ORDER

print(repr(models.default.name), models.gpt_4o.name)
print(VALUE, ORDER)
