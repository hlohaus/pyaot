def outer():
    routes = {}
    def route(path):
        def deco(fn):
            routes[path] = fn
            return fn
        return deco
    @route("/hi")
    def hi(name):
        return "hi " + name
    print(routes["/hi"]("bob"), hi("amy"))
    def shout(fn):
        def wrapper(*args, **kwargs):
            return fn(*args, **kwargs).upper()
        return wrapper
    @shout
    def greet(name, punct="!"):
        return "hello " + name + punct
    print(greet("amy"), greet("amy", punct="?"))
outer()
def target(a, b=2):
    return a + b
def forward(*args, **kwargs):
    return target(*args, **kwargs)
print(forward(1), forward(1, 5), forward(a=3), forward(a=3, b=4))
