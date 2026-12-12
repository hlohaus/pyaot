import argparse

parser = argparse.ArgumentParser(add_help=False)
_, remaining = parser.parse_known_args(
    ["api", "--port", "19473", "--no-gui"]
)
print(remaining)

parser.add_argument("mode", nargs="?")
args, remaining = parser.parse_known_args(
    ["api", "--port", "19473", "--no-gui"]
)
print(args.mode, remaining)
