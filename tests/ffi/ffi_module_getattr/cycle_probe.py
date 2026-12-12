import cycle

try:
    print(cycle.early)
except AttributeError:
    print("not initialized")
