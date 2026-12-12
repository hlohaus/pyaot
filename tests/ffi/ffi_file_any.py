import os
import importlib

def main():
    builtins = importlib.import_module("builtins")
    path = "/tmp/pyaot-file-any-" + str(os.getpid())
    with open(path, "wb") as stream:
        print(stream.write(builtins.bytes([97, 98, 99])))
    with open(path, "w", encoding="utf-8") as stream:
        print(stream.write(builtins.str("text")))
    with open(path, "r", encoding="utf-8") as stream:
        print(stream.read())
    os.unlink(path)


main()
