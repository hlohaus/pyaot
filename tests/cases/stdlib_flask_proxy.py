import http.client
import socket
import threading
import time

from flask import Flask

app = Flask(__name__)


@app.route("/boom")
def boom():
    raise RuntimeError("kaboom")


# WSGI path (a2wsgi-style): exception response must be iterable bytes.
status_holder = {}


def start_response(status, headers, exc_info=None):
    status_holder["status"] = status
    return lambda data: None


environ = {
    "REQUEST_METHOD": "GET",
    "PATH_INFO": "/boom",
    "QUERY_STRING": "",
    "SERVER_NAME": "localhost",
    "SERVER_PORT": "80",
    "wsgi.input": None,
    "wsgi.url_scheme": "http",
    "wsgi.errors": None,
    "HTTP_HOST": "localhost",
}
chunks = list(app(environ, start_response))
print("flask-500", status_holder["status"].split(" ")[0],
      len(b"".join(chunks)) > 0)

# CONNECT tunnel through a local proxy to a local origin.
origin = socket.socket()
origin.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
origin.bind(("127.0.0.1", 0))
origin.listen(1)
origin_port = origin.getsockname()[1]

proxy = socket.socket()
proxy.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
proxy.bind(("127.0.0.1", 0))
proxy.listen(1)
proxy_port = proxy.getsockname()[1]


def accept_retry(listener):
    while True:
        try:
            return listener.accept()
        except BlockingIOError:
            time.sleep(0.05)


def serve_origin():
    conn, _ = accept_retry(origin)
    data = b""
    while b"\r\n\r\n" not in data:
        try:
            chunk = conn.recv(4096)
        except BlockingIOError:
            time.sleep(0.05)
            continue
        if not chunk:
            break
        data += chunk
    body = b"tunnel-ok"
    conn.sendall(b"HTTP/1.1 200 OK\r\nContent-Length: " +
                 str(len(body)).encode() + b"\r\n\r\n" + body)
    conn.close()


def serve_proxy():
    conn, _ = accept_retry(proxy)
    data = b""
    while b"\r\n\r\n" not in data:
        chunk = conn.recv(4096)
        if not chunk:
            break
        data += chunk
    print("connect-line", data.split(b" ")[0].decode())
    upstream = socket.create_connection(("127.0.0.1", origin_port))
    conn.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")

    def pump(src, dst):
        try:
            while True:
                chunk = src.recv(4096)
                if not chunk:
                    break
                dst.sendall(chunk)
        except Exception:
            pass
        try:
            dst.shutdown(socket.SHUT_WR)
        except Exception:
            pass

    t = threading.Thread(target=pump, args=(conn, upstream))
    t.start()
    pump(upstream, conn)
    t.join()
    conn.close()
    upstream.close()


threading.Thread(target=serve_origin).start()
threading.Thread(target=serve_proxy).start()

conn = http.client.HTTPConnection("127.0.0.1", proxy_port, timeout=10)
conn.set_tunnel("127.0.0.1", origin_port)
conn.request("GET", "/hello")
resp = conn.getresponse()
print("tunnel", resp.status, resp.read().decode())
conn.close()
origin.close()
proxy.close()
