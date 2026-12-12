import lazy_module
import cycle

print([value for value in lazy_module.values])
print(lazy_module.existing)
try:
    print(lazy_module.missing)
except AttributeError:
    print("missing")
print(cycle.late)
