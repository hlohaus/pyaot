# --ffi-only: SystemExit code propagates to the process exit
# code (runner expects exit 3 and this stdout).
import sys

print("before exit")
sys.exit(3)
