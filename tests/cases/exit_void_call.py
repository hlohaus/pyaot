import sys


def cleanup():
    print("cleanup")


# sys.exit(void_call()) must compile (C: no void value use);
# branch not taken so the program continues.
if len(sys.argv) > 100:
    sys.exit(cleanup())
print("ok")
