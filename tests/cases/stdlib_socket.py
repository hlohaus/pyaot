import socket

print(socket.AF_INET, socket.SOCK_STREAM, socket.IPPROTO_TCP)
print(socket.inet_aton("127.0.0.1"),
      socket.inet_ntoa(b"\x7f\x00\x00\x01"))
print(socket.gethostbyname("localhost") in
      ("127.0.0.1", "::1"))
listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
listener.bind(("127.0.0.1", 0))
listener.listen(1)
port = listener.getsockname()[1]
print("port ok", port > 0)
client = socket.create_connection(("127.0.0.1", port), timeout=5)
client.sendall(b"ping")
server, address = listener.accept()
print(server.recv(100), address[0])
server.sendall(b"pong")
print(client.recv(100))
client.close()
server.close()
listener.close()
left, right = socket.socketpair()
left.sendall(b"pair")
print(right.recv(100))
left.close()
right.close()
