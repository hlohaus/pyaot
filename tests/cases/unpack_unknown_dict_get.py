class C:
    def __init__(self):
        self.style: dict = {}

    def rect(self):
        width, height = self.style.get("_rect", (24.6875, 18.0))
        return width + height


print(C().rect())
d = {"x": (1, 2)}
a, b = d.get("x", (0, 0))
print(a, b)
e: dict = {}
print(e.get("missing", "default"))
