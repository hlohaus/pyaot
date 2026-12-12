import os

os.environ["PYAOT_POP_A"] = "1"
print(os.environ.pop("PYAOT_POP_A"))
print("PYAOT_POP_A" in os.environ)
print(os.environ.pop("PYAOT_POP_A", None))
print(os.environ.pop("PYAOT_POP_A", "fallback"))
os.environ.pop("PYAOT_POP_A", None)
try:
    os.environ.pop("PYAOT_POP_A")
except KeyError as e:
    print("KeyError", e)
