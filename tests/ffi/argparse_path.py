import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--path", type=Path, default="default/file.txt")
args = parser.parse_args(["--path", "custom/file.txt"])
print(args.path)

defaults = parser.parse_args([])
print(defaults.path)
