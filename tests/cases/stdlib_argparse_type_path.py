# argparse type=Path (g4f client --output/--cookies-dir/
# --conversation-file/--edit) and arbitrary callable type=.
import argparse
from pathlib import Path

COOKIES_DIR = Path("/tmp/cookies")

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("-O", "--output", type=Path,
                    default=Path("/tmp/x"))
parser.add_argument("-c", "--cookies-dir", type=Path,
                    default=COOKIES_DIR)
parser.add_argument("--edit", type=Path, default=None)
parser.add_argument("--tag", type=Path, action="append",
                    default=None)
parser.add_argument("input", type=Path, nargs="?")

args = parser.parse_args(["-O", "out.txt", "--tag", "a",
                          "--tag", "b/c", "in.txt"])
print(repr(args.output))
print(repr(args.cookies_dir))
print(args.edit, args.output.parent, args.input.parent)
print([str(t) for t in args.tag])
print(isinstance(args.output, Path))

defaults = parser.parse_args([])
print(defaults.output, defaults.cookies_dir, defaults.input)


def shout(value):
    return value.upper() + "!"


parser2 = argparse.ArgumentParser(add_help=False)
parser2.add_argument("--name", type=shout, default="bob")
print(parser2.parse_args(["--name", "kevin"]).name)
print(parser2.parse_args([]).name)

parser3 = argparse.ArgumentParser(add_help=False)
parser3.add_argument("--item", action="append", default=None)
parser3.add_argument("input", nargs="*")
args3 = parser3.parse_args(["--item", "a", "--item", "b",
                            "hello", "world"])
print(args3.item, args3.input)
print(parser3.parse_args([]).item, parser3.parse_args([]).input)
