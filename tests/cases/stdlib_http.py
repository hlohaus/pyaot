import http.client
from http.cookiejar import Cookie, CookieJar
from http.cookies import Morsel, SimpleCookie
from http.server import BaseHTTPRequestHandler, HTTPServer


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        body = b"hello " + self.path.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Set-Cookie",
                         "session=abc; Path=/; HttpOnly")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        data = self.rfile.read(length)
        self.send_response(201)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data.upper())

    def log_message(self, format, *args):
        pass


server = HTTPServer(("127.0.0.1", 0), Handler)
port = server.server_address[1]
print("port ok", port > 0)
conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
conn.request("GET", "/path?q=1")
server.handle_request()
resp = conn.getresponse()
print(resp.status, resp.reason, resp.getheader("Content-Type"))
print(resp.read())
print(resp.getheader("Set-Cookie"))
conn.close()

conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
conn.request("POST", "/echo", body=b"abc",
             headers={"Content-Type": "text/plain"})
server.handle_request()
resp = conn.getresponse()
print(resp.status, resp.read())
conn.close()

conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
conn.request("DELETE", "/gone")
server.handle_request()
resp = conn.getresponse()
print(resp.status, b"501" in resp.read())
conn.close()
server.server_close()

cookie = SimpleCookie()
cookie.load('a=1; b="hello world"; session=xyz; Path=/; HttpOnly')
print(sorted(cookie.keys()), cookie["a"].value,
      cookie["b"].value, cookie["session"]["path"],
      cookie["session"]["httponly"])
print(cookie.output(header="").replace("\r\n", "|"))
morsel = Morsel()
morsel.set("k", "v v", '"v v"')
morsel["path"] = "/x"
morsel["max-age"] = "60"
morsel["secure"] = True
morsel["httponly"] = True
print(morsel.output(header=""))
print(repr(morsel))

jar = CookieJar()
jar.set_cookie(Cookie(
    version=0, name="n", value="v", port=None,
    port_specified=False, domain=".example.com",
    domain_specified=True, domain_initial_dot=True, path="/",
    path_specified=True, secure=True, expires=None, discard=True,
    comment=None, comment_url=None, rest={"HttpOnly": None},
    rfc2109=False))
print(len(jar), [(c.name, c.value, c.domain, c.secure,
                  c.is_expired()) for c in jar])
jar.clear()
print(len(jar))
