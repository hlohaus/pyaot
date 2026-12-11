# Package __init__ importing a submodule that imports the package.
from . import core

VERSION = "1.0"

def describe():
    return "pkg " + VERSION + " core=" + core.NAME
