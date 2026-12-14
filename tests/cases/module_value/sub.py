class Model:
    def __init__(self, name):
        self.name = name

default = Model("")
gpt_4o = Model("gpt-4o")
plain = 42
text = "hi"
items = [1, 2]
mapping = {"a": 1}

def func():
    return 7

class Thing:
    pass

def __getattr__(name):
    if name == "dynamic":
        return "dyn-" + name
    raise AttributeError(name)
