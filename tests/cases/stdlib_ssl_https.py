import asyncio
import http.client
import os
import socket
import ssl
import subprocess
import tempfile

import aiohttp
import requests
import requests.exceptions

tmp = tempfile.mkdtemp()
cert = os.path.join(tmp, "cert.pem")
key = os.path.join(tmp, "key.pem")
made = subprocess.run(
    ["openssl", "req", "-x509", "-newkey", "rsa:2048",
     "-keyout", key, "-out", cert, "-days", "1", "-nodes",
     "-subj", "/CN=localhost",
     "-addext", "subjectAltName=DNS:localhost,IP:127.0.0.1"],
    capture_output=True, text=True)
print("cert made", made.returncode == 0)

SERVER = """
import ssl, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class H(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass
    def do_GET(self):
        body = b"hello-tls"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
ctx.load_cert_chain(sys.argv[1], sys.argv[2])
ctx.set_alpn_protocols(["http/1.1"])
srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
srv.socket = ctx.wrap_socket(srv.socket, server_side=True)
print(srv.server_address[1], flush=True)
srv.serve_forever()
"""

proc = subprocess.Popen(["python3", "-c", SERVER, cert, key],
                        stdout=subprocess.PIPE, text=True)
port = int(proc.stdout.readline().strip())
proc.stdout.close()
base = "https://127.0.0.1:" + str(port)
print("port ok", port > 0)
print("openssl version", ssl.OPENSSL_VERSION.startswith("OpenSSL"),
      ssl.HAS_ALPN, ssl.CERT_REQUIRED)

default_ctx = ssl.create_default_context()
print("default ctx", default_ctx.verify_mode,
      default_ctx.check_hostname)
unverified = ssl._create_unverified_context()
print("unverified ctx", unverified.verify_mode,
      unverified.check_hostname)

# Raw TLS with ALPN, unverified.
unverified.set_alpn_protocols(["http/1.1"])
raw = socket.create_connection(("127.0.0.1", port), timeout=5)
tls = unverified.wrap_socket(raw, server_hostname="localhost")
print("tls version", tls.version().startswith("TLS"))
print("cipher", bool(tls.cipher()[0]), tls.cipher()[2] > 0)
print("alpn", tls.selected_alpn_protocol())
print("peercert unverified", tls.getpeercert())
tls.sendall(b"GET / HTTP/1.0\r\nHost: localhost\r\n\r\n")
data = b""
while True:
    chunk = tls.recv(4096)
    if not chunk:
        break
    data += chunk
print("raw status", data.split(b"\r\n")[0].decode())
print("raw body", data.endswith(b"hello-tls"))
tls.close()

# Verified against the self-signed cert as CA, hostname check on.
verified = ssl.create_default_context(cafile=cert)
verified.minimum_version = ssl.TLSVersion.TLSv1_2
print("min version", verified.minimum_version)
raw = socket.create_connection(("127.0.0.1", port), timeout=5)
tls = verified.wrap_socket(raw, server_hostname="localhost")
print("peercert subject", tls.getpeercert()["subject"])
tls.close()

# cadata form of load_verify_locations.
cadata_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
cadata_ctx.check_hostname = False
with open(cert) as f:
    cadata_ctx.load_verify_locations(cadata=f.read())
raw = socket.create_connection(("127.0.0.1", port), timeout=5)
tls = cadata_ctx.wrap_socket(raw, server_hostname="localhost")
print("cadata ok", tls.version().startswith("TLS"))
tls.close()

# Verification against the system CA bundle must fail.
try:
    raw = socket.create_connection(("127.0.0.1", port), timeout=5)
    bad = default_ctx.wrap_socket(raw, server_hostname="localhost")
    print("verify none", bad.version())
    bad.close()
except ssl.SSLCertVerificationError:
    print("verify cert-error")
except ssl.SSLError:
    print("verify ssl-error")

# http.client HTTPSConnection.
conn = http.client.HTTPSConnection(
    "127.0.0.1", port, timeout=5,
    context=ssl._create_unverified_context())
conn.request("GET", "/")
resp = conn.getresponse()
print("http.client", resp.status, resp.read())
conn.close()

# requests: verify=False, verify=<cafile>, verify=True fails.
resp = requests.get(base + "/", verify=False, timeout=5)
print("requests unverified", resp.status_code, resp.text)
resp = requests.get("https://localhost:" + str(port) + "/",
                    verify=cert, timeout=5)
print("requests verified", resp.status_code, resp.text)
try:
    requests.get(base + "/", timeout=5)
    print("requests verify none")
except requests.exceptions.SSLError:
    print("requests verify ssl-error")


async def amain():
    connector = aiohttp.TCPConnector(ssl=False)
    async with aiohttp.ClientSession(
            connector=connector) as session:
        async with session.get(base + "/") as resp:
            print("aio connector ssl=False", resp.status,
                  await resp.text())
    async with aiohttp.ClientSession() as session:
        async with session.get(base + "/", ssl=False) as resp:
            print("aio request ssl=False", resp.status,
                  await resp.text())
        try:
            async with session.get(base + "/") as resp:
                print("aio verify none", resp.status)
                await resp.read()
        except aiohttp.ClientError:
            print("aio verify client-error")


asyncio.run(amain())
proc.terminate()
print("done")
