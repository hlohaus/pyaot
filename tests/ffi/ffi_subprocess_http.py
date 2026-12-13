# Under --ffi, subprocess/socket/http resolve to real stdlib.
import http.client
import socket
import subprocess
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer

result = subprocess.run(["echo", "ffi"], capture_output=True,
                        text=True)
print(result.returncode, result.stdout.strip())
print(socket.inet_ntoa(b"\x7f\x00\x00\x01"))


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"ffi-http"
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


server = HTTPServer(("127.0.0.1", 0), Handler)
port = server.server_address[1]
conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
conn.request("GET", "/")
server.handle_request()
resp = conn.getresponse()
print(resp.status, resp.read())
conn.close()
server.server_close()
cookie = SimpleCookie("a=1; b=2")
print(sorted(cookie.keys()), cookie["a"].value)
