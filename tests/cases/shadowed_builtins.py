# Module variables / locals shadowing builtin names: lookup and
# calls dispatch on the variable, not the builtin (g4f gTTS
# module has a module-level dict named `locals`).
locals = {"en": ["English", "en"], "fr": ["French", "fr"]}
models = {locale[0]: locale[1] for locale in locals.values()}
print(models)
print(sorted(locals.keys()))

id = lambda x: x + 100
print(id(1))

type = {"a": 1}
print(type["a"], sorted(type.keys()))

format = "fmt"
print(format.upper())

list = [3, 1, 2]
print(sorted(list), list[0])


def use_local():
    dict = {"k": "v"}
    return dict["k"], sorted(dict.keys())


print(use_local())
print(len("abc"), str(42))
