import argparse
import inspect
import threading

parser = argparse.ArgumentParser(prog="tool",
                                 description="Demo tool")
parser.add_argument("input", help="input file")
parser.add_argument("-v", "--verbose", action="store_true",
                    help="verbose")
parser.add_argument("-o", "--output", default="out.txt")
parser.add_argument("--count", type=int, default=3)
parser.add_argument("--mode", choices=["fast", "slow"],
                    default="fast")
args = parser.parse_args(["in.txt", "-v", "--count", "5"])
print(args.input, bool(args.verbose), args.output,
      int(args.count), args.mode)
parser.add_argument("--no-gui", default=False, action="store_true")
args2 = parser.parse_args(["--output=result.txt", "data.csv"])
print(bool(args2.no_gui))
print(args2.input, bool(args2.verbose), args2.output,
      int(args2.count))

sub = argparse.ArgumentParser(prog="app")
subs = sub.add_subparsers(dest="command")
login = subs.add_parser("login")
login.add_argument("--user", required=True)
subs.add_parser("logout")
parsed = sub.parse_args(["login", "--user", "kevin"])
print(parsed.command, parsed.user)

lock = threading.Lock()
print(lock.acquire(), lock.locked(), lock.acquire(blocking=False))
lock.release()
print(lock.locked())
r = threading.RLock()
with r:
    print(r.acquire())
event = threading.Event()
print(event.is_set(), event.wait(timeout=0))
event.set()
print(event.is_set(), event.wait())
print(threading.current_thread().name, threading.active_count())
print(inspect.isclass(int), inspect.isfunction(int))
