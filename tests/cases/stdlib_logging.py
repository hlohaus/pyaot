import logging
import sys

logging.basicConfig(level=logging.DEBUG, stream=sys.stdout,
                    format="%(levelname)s %(name)s: %(message)s")
log = logging.getLogger("app.db")
log.debug("connecting to %s", "db1")
log.info("ready")
log.warning("slow %s", "query")
child = logging.getLogger("app.db.pool")
child.error("pool empty")
print(log.getEffectiveLevel(), child.parent.name,
      log.isEnabledFor(logging.DEBUG))
log.setLevel(logging.ERROR)
log.warning("suppressed")
log.error("shown")

handler = logging.StreamHandler(sys.stdout)
handler.setFormatter(logging.Formatter(logging.BASIC_FORMAT))
g = logging.getLogger("g4f")
g.addHandler(handler)
g.setLevel(logging.ERROR)
g.propagate = False
g.error("oops")
g.info("hidden")
print(logging.getLevelName(30), logging.getLogger().name)


class Message:
    def __str__(self):
        return "custom message"


g.error(Message())
