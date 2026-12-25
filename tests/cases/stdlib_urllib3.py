import subprocess

import urllib3
from urllib3.util import Retry, Timeout, parse_url
from urllib3.exceptions import MaxRetryError

SERVER = """
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class Handler(BaseHTTPRequestHandler):
    counts = {}
    def log_message(self, *args):
        pass
    def _send(self, code, body, ctype="text/plain", extra=None):
        data = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)
    def do_GET(self):
        Handler.counts[self.path] = Handler.counts.get(self.path, 0) + 1
        if self.path == "/hello":
            self._send(200, "hello world", extra={"X-Test": "yes"})
        elif self.path == "/redir":
            self._send(302, "", extra={"Location": "/hello"})
        elif self.path == "/flaky":
            if Handler.counts[self.path] < 3:
                self._send(503, "busy")
            else:
                self._send(200, "recovered")
        elif self.path == "/json":
            self._send(200, json.dumps({"a": [1, 2]}), "application/json")
        elif self.path.startswith("/echo"):
            self._send(200, self.path)
        else:
            self._send(404, "nope")
    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        self._send(200, body, self.headers.get("Content-Type", "text/plain"))

srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
print(srv.server_address[1], flush=True)
srv.serve_forever()
"""

proc = subprocess.Popen(["python3", "-c", SERVER],
                        stdout=subprocess.PIPE, text=True)
port = int(proc.stdout.readline().strip())
proc.stdout.close()
base = "http://127.0.0.1:" + str(port)

print(int(urllib3.__version__.split(".")[0]) >= 1)
u = parse_url("https://user:pw@example.com:8443/p?q=1#f")
print(u.scheme, u.auth, u.host, u.port, u.path,
      u.query, u.fragment, u.request_uri)
print(parse_url(base + "/hello").host)

http = urllib3.PoolManager()
resp = http.request("GET", base + "/hello")
print(resp.status, resp.data, resp.headers.get("x-test"),
      resp.reason)
resp = http.request("GET", base + "/redir")
print("redirect", resp.status, resp.data)
resp = http.request("GET", base + "/json")
print(resp.json())
resp = http.request("GET", base + "/echo",
                    fields={"q": "a b", "n": "2"})
print(resp.data)
resp = http.request("POST", base + "/submit",
                    fields={"name": "kevin", "n": "3"})
print(resp.status, b"kevin" in resp.data,
      "multipart/form-data" in
      (resp.headers.get("Content-Type") or ""))
resp = urllib3.request("POST", base + "/api",
                       json={"x": 1})
print(resp.data)
resp = http.request(
    "GET", base + "/flaky",
    retries=Retry(total=5, status_forcelist=[503]))
print("retry", resp.status, resp.data)
try:
    http.request("GET", "http://127.0.0.1:1/down",
                 retries=Retry(total=1))
    print("connect allowed")
except MaxRetryError:
    print("MaxRetryError")

pool = urllib3.connection_from_url(base)
resp = pool.urlopen("GET", "/hello",
                    preload_content=False)
print("pool", resp.status)
print(list(resp.stream(5)))

t = Timeout(connect=2.0, read=5.0)
print(t.connect_timeout, t.read_timeout)
r = Retry(total=3, status_forcelist=[500])
print(r.is_retry("GET", 500), r.is_retry("POST", 500),
      r.is_exhausted())
body, ctype = urllib3.encode_multipart_formdata(
    {"a": "1"}, boundary="BOUND")
print(ctype, body)

proc.terminate()
