class AppError(Exception):
    pass

class ConfigError(AppError):
    def __init__(self, key: str):
        super().__init__("bad config: " + key)
        self.key = key

class NotFoundError(AppError):
    pass

def load(key: str) -> str:
    if key == "missing":
        raise NotFoundError("no such key")
    if key == "bad":
        raise ConfigError(key)
    return "value"

for key in ["ok", "missing", "bad"]:
    try:
        print(load(key))
    except ConfigError as e:
        print("config", e.key, str(e), repr(e))
    except AppError as e:
        print("app", str(e))

try:
    raise ConfigError("db")
except ValueError:
    print("value")
except Exception as e:
    print("generic", e)

try:
    raise AppError("plain")
except Exception:
    print("caught generic")

err = NotFoundError("stored")
try:
    raise err
except NotFoundError as e:
    print("stored", e.args[0], len(e.args))

print(AppError("direct"), repr(AppError()))
