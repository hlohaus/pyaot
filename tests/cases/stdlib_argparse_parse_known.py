import argparse

parser = argparse.ArgumentParser(add_help=False)
parser.add_argument("mode", choices=["client"], nargs="?")
parser.add_argument("--api-key", default=None)
args, remaining = parser.parse_known_args(
    ["client", "--help", "extra"]
)
print(args.mode, args.api_key is None, remaining)

root_parser = argparse.ArgumentParser(add_help=False)
_, unknown = root_parser.parse_known_args(["0", "--no-gui"])
print(unknown)

api_parser = argparse.ArgumentParser()
api_parser.add_argument("--ignore-cookie-files", action="store_true")
api_parser.add_argument("--g4f-api-key", default=None)
api_args = api_parser.parse_args([])
print(bool(api_args.ignore_cookie_files), api_args.g4f_api_key is None)
