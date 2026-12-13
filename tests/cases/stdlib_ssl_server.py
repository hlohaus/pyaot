import os
import socket
import ssl
import subprocess
import tempfile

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

CLIENT = """
import socket, ssl, sys
port = int(sys.argv[1])
mode = sys.argv[2]
if mode == "client-cert":
    ctx = ssl.create_default_context(cafile=sys.argv[3])
    ctx.load_cert_chain(sys.argv[3], sys.argv[4])
else:
    ctx = ssl._create_unverified_context()
ctx.set_alpn_protocols(["http/1.1"])
raw = socket.create_connection(("127.0.0.1", port), timeout=5)
tls = ctx.wrap_socket(raw, server_hostname="localhost")
print("client alpn", tls.selected_alpn_protocol(), flush=True)
tls.sendall(b"GET / HTTP/1.0\\r\\nHost: localhost\\r\\n\\r\\n")
data = b""
while True:
    chunk = tls.recv(4096)
    if not chunk:
        break
    data += chunk
print("client body", data.endswith(b"hello-from-server"),
      flush=True)
tls.close()
"""


def serve_once(context, mode):
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    port = listener.getsockname()[1]
    proc = subprocess.Popen(
        ["python3", "-c", CLIENT, str(port), mode, cert, key],
        stdout=subprocess.PIPE, text=True)
    conn, _addr = listener.accept()
    listener.close()
    tls = context.wrap_socket(conn, server_side=True)
    print(mode, "tls", tls.version().startswith("TLS"),
          "alpn", tls.selected_alpn_protocol())
    peer = tls.getpeercert()
    print(mode, "peercert subject",
          peer.get("subject") if peer else None)
    request = tls.recv(4096)
    print(mode, "request", request.split(b"\r\n")[0].decode())
    body = b"hello-from-server"
    tls.sendall(b"HTTP/1.0 200 OK\r\nContent-Length: " +
                str(len(body)).encode() + b"\r\n\r\n" + body)
    tls.close()
    out, _err = proc.communicate()
    for line in out.splitlines():
        print(line)
    print(mode, "client exit", proc.returncode)


server_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
server_ctx.load_cert_chain(cert, key)
server_ctx.set_alpn_protocols(["http/1.1"])
serve_once(server_ctx, "plain")

# Mutual TLS: require and verify a client certificate.
mtls_ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
mtls_ctx.load_cert_chain(cert, key)
mtls_ctx.load_verify_locations(cafile=cert)
mtls_ctx.verify_mode = ssl.CERT_REQUIRED
mtls_ctx.set_alpn_protocols(["http/1.1"])
serve_once(mtls_ctx, "client-cert")
print("done")
