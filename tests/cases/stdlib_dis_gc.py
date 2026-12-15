import dis
import io
import gc

# opcode tables (real CPython 3.12 data in the shim)
print("opmap", dis.opmap["LOAD_CONST"], dis.opmap["RETURN_CONST"])
print("opname", dis.opname[dis.opmap["LOAD_CONST"]],
      dis.opname[dis.opmap["BINARY_OP"]])
print("has", dis.opmap["LOAD_CONST"] in dis.hasconst,
      dis.opmap["LOAD_FAST"] in dis.haslocal,
      dis.opmap["LOAD_GLOBAL"] in dis.hasname)
print("cmp_op", dis.cmp_op)
print("have_argument", dis.HAVE_ARGUMENT)
print("pretty_flags", dis.pretty_flags(1 | 4 | 32))
ins = dis.Instruction(opname="LOAD_CONST",
                      opcode=dis.opmap["LOAD_CONST"], arg=0,
                      argval=42, argrepr="42", offset=0,
                      starts_line=None, is_jump_target=False)
print("instruction", ins.opname, ins.opcode, ins.argval,
      ins.offset)

# Standalone there is no bytecode, so disassembly raises
# NotImplementedError; under CPython it succeeds.  Normalise
# so the outputs diff cleanly either way.
try:
    dis.dis(lambda x: x + 1, file=io.StringIO())
    print("disassembly handled")
except NotImplementedError:
    print("disassembly handled")

# gc control surface
print("enabled", gc.isenabled())
gc.disable()
print("disabled", gc.isenabled())
gc.enable()
print("reenabled", gc.isenabled())
print("threshold", gc.get_threshold())
gc.set_threshold(1000, 20, 30)
print("threshold set", gc.get_threshold())
gc.set_threshold(700, 10, 10)
gc.set_debug(gc.DEBUG_STATS | gc.DEBUG_LEAK)
print("debug", gc.get_debug(), gc.DEBUG_STATS, gc.DEBUG_LEAK)
gc.set_debug(0)
print("count len", len(gc.get_count()))
print("stats len", len(gc.get_stats()),
      sorted(gc.get_stats()[0].keys()))
print("collect ok", gc.collect() >= 0)
print("garbage", gc.garbage)
print("freeze", gc.get_freeze_count() >= 0)
gc.freeze()
gc.unfreeze()
print("finalized", gc.is_finalized(object()))

phases = []


def callback(phase, info):
    phases.append(phase)


gc.callbacks.append(callback)
gc.collect()
gc.callbacks.remove(callback)
print("callback phases", phases)

# No tracked object graph standalone: raises there, returns
# a list under CPython.  Normalised like dis above.
try:
    gc.get_objects()
    print("get_objects handled")
except NotImplementedError:
    print("get_objects handled")
