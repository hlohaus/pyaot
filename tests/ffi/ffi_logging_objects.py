import importlib
import logging


class Capture(logging.Handler):
    def emit(self, record):
        print(record.getMessage())


log = logging.getLogger("object-messages")
log.addHandler(Capture())
log.propagate = False
log.setLevel(logging.ERROR)

try:
    importlib.import_module("builtins").int("not-a-number")
except Exception as error:
    log.exception(error)

log.error(importlib.import_module("decimal").Decimal("12.5"))
log.error(42)
log.error("value: %s", "ok")
logging.LoggerAdapter(log, {}).error(ValueError("adapter"))
