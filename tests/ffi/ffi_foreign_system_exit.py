# Foreign code calling sys.exit(0) after an unflushed print:
# CPython prints the line and exits 0 with no message.  The
# SystemExit arrives in native code as an unhandled exception;
# it must exit with its code (not print "SystemExit: 0" and
# exit 1) and the embedded interpreter's buffered stdout must
# be flushed on the way out.
import importlib.util
import os

mod_path = os.path.abspath("exitmod.py")
with open(mod_path, "w") as f:
    f.write("import sys\n"
            "def main():\n"
            "    print('g4f 9.2.2')\n"
            "    sys.exit(0)\n")
spec = importlib.util.spec_from_file_location("exitmod", mod_path)
exitmod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exitmod)
exitmod.main()
print("unreachable")
