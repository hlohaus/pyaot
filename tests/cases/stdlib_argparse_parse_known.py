import argparse

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("mode", choices=["client"], nargs="?")
parser.add_argument("--api-key", default=None)
args, remaining = parser.parse_known_args(
    ["client", "--help", "extra"]
)
print(args.mode, args.api_key is None, remaining)
