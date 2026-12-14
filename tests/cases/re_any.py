import re
from typing import Any
def check(provider: Any):
    server_id = provider[7:].strip()
    print(repr(server_id))
    print("match" if re.fullmatch(r"[A-Za-z0-9_-]+", server_id) else "no match")
    print(re.search(r"srv_\w+", provider))
    print(re.match(r"custom:", provider))
    print(re.findall(r"\w+", provider))
    print(re.sub(r"srv", "SRV", provider))
    print(re.split(r":", provider))
check("custom:srv_abc123")
def check2(pattern: Any, text: Any):
    print(re.search(pattern, text))
    print(re.escape(text))
check2(r"srv_\w+", "custom:srv_abc123")
