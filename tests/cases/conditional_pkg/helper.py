try:
    import nonexistent_pkg_xyz
    HAS = True
except ImportError:
    HAS = False
if HAS:
    class Thing:
        def m(self):
            return "real"
else:
    class Thing:
        def m(self):
            return "fallback"
def __getattr__(name):
    if name == "lazy_value":
        return 42
    raise AttributeError(name)
