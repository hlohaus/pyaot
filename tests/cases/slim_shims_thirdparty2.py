import os
import tempfile

from click import Argument, Command, Option
from dotenv import dotenv_values
from python_socks import ProxyType, parse_proxy_url

# click command/group parsing
def greet(name, count):
    print("hello", name, count)

cmd = Command("greet", callback=greet, params=[
    Argument(["name"]),
    Option(["--count"], type=int, default=1),
])
cmd.main(args=["world", "--count", "2"], standalone_mode=False)

# dotenv
with tempfile.NamedTemporaryFile("w", delete=False,
                                 suffix=".env") as f:
    f.write("A=1\nB='two'\nexport C=3\n# comment\n")
    env_path = f.name
print(dotenv_values(env_path))
os.unlink(env_path)

