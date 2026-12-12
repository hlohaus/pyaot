# Closure variable that is dict-or-callable, guarded by callable()
def make(env_source):
    base_env = env_source

    def values():
        return dict(base_env() if callable(base_env) else base_env)

    return values


print(make({"a": "1"})())
print(make(lambda: {"b": "2"})())
