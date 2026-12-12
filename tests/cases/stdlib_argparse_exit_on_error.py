import argparse

mode_parser = argparse.ArgumentParser(exit_on_error=False, add_help=False)
mode_parser.add_argument(
    "mode", nargs="?", choices=["api", "gui"], default="api"
)
remaining = ["--workers", "1", "--no-gui", "--port", "1340"]
try:
    args, remaining = mode_parser.parse_known_args(remaining)
    print("parsed", args.mode, remaining)
except (argparse.ArgumentError, SystemExit):
    print("fallback api", remaining)
