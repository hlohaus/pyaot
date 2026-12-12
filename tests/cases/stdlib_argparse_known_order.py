import argparse

# Two-stage parse like a mode-dispatching CLI: unknown extras must
# keep their original order across both parse_known_args calls.
argv = ["api", "--workers", "1", "--no-gui", "--port", "1340"]
first = argparse.ArgumentParser(prog="g4f", add_help=False)
first.add_argument("--version", "-v", action="store_true")
args, remaining = first.parse_known_args(argv)
print(remaining)
mode = argparse.ArgumentParser(add_help=False)
mode.add_argument("mode", nargs="?", choices=["api", "gui"], default="api")
args, remaining = mode.parse_known_args(remaining)
print(args.mode, remaining)
api = argparse.ArgumentParser(add_help=False)
api.add_argument("--workers", type=int, default=None)
api.add_argument("--no-gui", action="store_true")
api.add_argument("--port", default=None)
args = api.parse_args(remaining)
print(args.workers, bool(args.no_gui), args.port)
