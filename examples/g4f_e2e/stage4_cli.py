# CLI entry (offline): parse the real g4f API/GUI CLI arguments
# with one worker and print the effective configuration. No server
# is started and no provider/network call is made; serving would be
# `g4f api --workers 1` (see serve_api.py for the uvicorn launcher).
from g4f.cli import get_api_parser

args = get_api_parser().parse_args(["--workers", "1"])
print("workers", args.workers)
print("port", args.port)
print("bind", args.bind)
# bool(): pyaot's argparse shim stores store_true as "1"/"" (documented
# deviation); CPython stores True/False. Truthiness matches.
print("no_gui", bool(args.no_gui))
print("debug", bool(args.debug))
