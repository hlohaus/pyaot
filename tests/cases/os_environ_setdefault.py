import os

print(os.environ.setdefault("PYAOT_TEST_SETDEFAULT_EXISTING", "fallback"))
print(os.environ.setdefault("PYAOT_TEST_SETDEFAULT_NEW_7F3B", "created"))
