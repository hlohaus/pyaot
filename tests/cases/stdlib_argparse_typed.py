# argparse typed values: type=int/float/str, store_true/store_false,
# BooleanOptionalAction, typed choices/defaults, append/nargs lists.
import argparse

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("--workers", type=int, default=None)
parser.add_argument("--ratio", type=float, default="1.5")
parser.add_argument("--timeout", type=int, default="30")
parser.add_argument("--port", default=8080)
parser.add_argument("--name", type=str, default="g4f")
parser.add_argument("--level", type=int, choices=[1, 2, 3], default=2)
parser.add_argument("--mode", choices=["fast", "slow"], default="fast")
parser.add_argument("--debug", action="store_true")
parser.add_argument("--gui", action="store_false")
parser.add_argument("--access-log", action="store_true", default=True)
parser.add_argument("--no-access-log", dest="access_log",
                    action="store_false")
parser.add_argument("--cache", action=argparse.BooleanOptionalAction)
parser.add_argument("--color", action=argparse.BooleanOptionalAction,
                    default=True)
parser.add_argument("-v", action="count")
parser.add_argument("--tag", action="append", type=int)
parser.add_argument("--pair", action="append", nargs="+", type=float)
parser.add_argument("--nums", nargs="+", type=int, default=[])
parser.add_argument("--fixed", nargs=2, type=int)
parser.add_argument("--opt", nargs="?", const="7", type=int)
parser.add_argument("--const", action="store_const", const=42)
parser.add_argument("count", type=int, nargs="?", default=0)

args = parser.parse_args([])
print(args.workers, args.ratio, args.timeout, args.port, args.name)
print(args.level, args.mode, args.debug, args.gui, args.access_log)
print(args.cache, args.color, args.v, args.tag, args.pair)
print(args.nums, args.fixed, args.opt, args.const, args.count)
print(type(args.ratio).__name__, type(args.timeout).__name__,
      type(args.port).__name__, type(args.debug).__name__)

args = parser.parse_args(
    ["--workers", "4", "--ratio", "2.5", "--level", "3",
     "--debug", "--gui", "--no-access-log", "--cache", "--no-color",
     "-v", "-v", "--tag", "1", "--tag", "2",
     "--pair", "1.5", "2.5", "--pair", "3.5",
     "--nums", "5", "6", "--fixed", "7", "8", "--opt",
     "--const", "9"])
print(args.workers + 1, args.ratio * 2, args.level, args.mode)
print(args.debug is True, args.gui is False, args.access_log is False)
print(args.cache is True, args.color is False, args.v)
print(args.tag, args.pair, args.nums, args.fixed)
print(args.opt, args.const, args.count, args.count + 1)
print([type(x).__name__ for x in args.tag],
      [type(x).__name__ for x in args.nums])

args = parser.parse_args(["--no-cache", "--opt", "11", "--access-log"])
print(args.cache is False, args.opt, args.access_log is True)

# append default list is copied, not mutated across parses
parser2 = argparse.ArgumentParser(add_help=False)
parser2.add_argument("--item", action="append", default=[1])
print(parser2.parse_args(["--item", "2"]).item)
print(parser2.parse_args([]).item)

# invalid typed choice / value raise ArgumentError (exit_on_error=False)
parser3 = argparse.ArgumentParser(add_help=False, exit_on_error=False)
parser3.add_argument("--level", type=int, choices=[1, 2, 3])
parser3.add_argument("--workers", type=int)
for argv in (["--level", "5"], ["--workers", "x"]):
    try:
        parser3.parse_args(argv)
        print("no error", argv)
    except argparse.ArgumentError:
        print("ArgumentError", argv)
