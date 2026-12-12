import cycle_probe


def __getattr__(name):
    return "late"
