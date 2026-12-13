import asyncio
import subprocess
import sys

import aiohttp
import requests
import requests.exceptions

SERVER = """
import json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class H(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def _send(self, code, body, ctype="application/json", extra=None):
        data = body if isinstance(body, bytes) else body.encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        for k, v in (extra or []):
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)
    def do_GET(self):
        if self.path.startswith("/json"):
            self._send(200, json.dumps({"path": self.path,
                                        "cookie": self.headers.get("Cookie", "")}),
                       extra=[("Set-Cookie", "session=abc; Path=/"),
                              ("X-Test", "yes")])
        elif self.path == "/redirect":
            self._send(302, b"", extra=[("Location", "/json")])
        elif self.path == "/lines":
            self._send(200, b"one\\ntwo\\nthree\\n", "text/plain")
        elif self.path == "/slow":
            time.sleep(2)
            self._send(200, b"slow", "text/plain")
        else:
            self._send(404, json.dumps({"error": "nope"}))
    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        data = self.rfile.read(length)
        self._send(201, json.dumps({
            "body": data.decode("utf-8", "replace"),
            "ctype": self.headers.get("Content-Type", "")}))

srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
print(srv.server_address[1], flush=True)
srv.serve_forever()
"""

proc = subprocess.Popen(["python3", "-c", SERVER],
                        stdout=subprocess.PIPE, text=True)
port = int(proc.stdout.readline().strip())
proc.stdout.close()
base = "http://127.0.0.1:" + str(port)
print("port ok", port > 0)


async def amain():
    timeout = aiohttp.ClientTimeout(total=5)
    print("timeout", timeout.total)
    connector = aiohttp.TCPConnector(limit=10)
    async with aiohttp.ClientSession(
            timeout=timeout, connector=connector,
            headers={"X-Base": "1"}) as session:
        async with session.get(base + "/json",
                               params={"q": "a b"}) as resp:
            print("aio get", resp.status, resp.ok,
                  resp.headers.get("x-test"),
                  resp.content_type)
            data = await resp.json()
            print("aio json", data["path"], data["cookie"])
            print("aio text has session",
                  "session" in await resp.text())
        async with session.get(base + "/json") as resp:
            data = await resp.json()
            print("aio cookie sent", data["cookie"])
        resp = await session.post(base + "/echo",
                                  json={"a": 1})
        print("aio post", resp.status, await resp.json())
        resp.close()
        form = aiohttp.FormData()
        form.add_field("name", "value")
        form.add_field("file", b"filedata", filename="f.txt",
                       content_type="text/plain")
        async with session.post(base + "/echo",
                                data=form) as resp:
            data = await resp.json()
            print("aio form", resp.status,
                  "multipart/form-data" in data["ctype"],
                  "filedata" in data["body"],
                  'name="name"' in data["body"])
        async with session.get(base + "/redirect") as resp:
            print("aio redirect", resp.status,
                  len(resp.history), str(resp.url).endswith("/json"))
            await resp.read()
        async with session.get(base + "/lines") as resp:
            lines = []
            async for line in resp.content:
                lines.append(line)
            print("aio lines", lines)
        async with session.get(base + "/missing") as resp:
            print("aio 404", resp.status, resp.ok)
            try:
                resp.raise_for_status()
                print("aio raise none")
            except aiohttp.ClientResponseError as exc:
                print("aio raise", exc.status)
            await resp.read()
        try:
            async with session.get(base + "/slow",
                                   timeout=aiohttp.ClientTimeout(
                                       total=0.2)) as resp:
                await resp.read()
            print("aio timeout none")
        except (aiohttp.ServerTimeoutError, TimeoutError):
            print("aio timeout raised")
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get("https://127.0.0.1:9/") as resp:
                print("aio https", resp.status)
    except aiohttp.ClientError:
        print("aio https client-error")
    print("wsmsg", aiohttp.WSMsgType.TEXT,
          aiohttp.WSMsgType.BINARY, aiohttp.WSMsgType.CLOSE)


asyncio.run(amain())

resp = requests.get(base + "/json", params={"q": "x"},
                    timeout=5)
print("req get", resp.status_code, resp.ok,
      resp.headers.get("X-Test"), resp.json()["path"])
print("req cookie", resp.cookies.get("session"))
session = requests.Session()
resp = session.get(base + "/json", timeout=5)
print("req session cookie", resp.json()["cookie"])
resp = session.get(base + "/json", timeout=5)
print("req session cookie2", resp.json()["cookie"])
resp = requests.post(base + "/echo", json={"b": 2}, timeout=5)
print("req post", resp.status_code, resp.json())
resp = requests.post(base + "/echo", data={"k": "v v"},
                     timeout=5)
print("req form", resp.json())
resp = requests.post(
    base + "/echo",
    files={"file": ("f.txt", b"filedata", "text/plain")},
    timeout=5)
data = resp.json()
print("req files", "multipart/form-data" in data["ctype"],
      "filedata" in data["body"])
resp = requests.get(base + "/redirect", timeout=5)
print("req redirect", resp.status_code, len(resp.history),
      str(resp.url).endswith("/json"))
resp = requests.get(base + "/lines", timeout=5)
print("req lines", list(resp.iter_lines()))
print("req chunks", list(resp.iter_content(3)))
resp = requests.get(base + "/missing", timeout=5)
print("req 404", resp.status_code, resp.ok, bool(resp))
try:
    resp.raise_for_status()
    print("req raise none")
except requests.exceptions.HTTPError as exc:
    print("req raise", exc.response.status_code)
try:
    requests.get(base + "/slow", timeout=0.2)
    print("req timeout none")
except requests.exceptions.Timeout:
    print("req timeout raised")
try:
    requests.get("https://127.0.0.1:9/", timeout=5)
    print("req https none")
except requests.exceptions.RequestException:
    print("req https request-error")
print("codes", requests.codes.ok, requests.codes.not_found)
proc.terminate()
print("done")
