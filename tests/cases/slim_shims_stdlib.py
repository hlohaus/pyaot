import netrc
import os
import selectors
import socket
import tempfile

# netrc real parser
with tempfile.NamedTemporaryFile("w", delete=False) as f:
    f.write("machine example.com login alice password secret\n"
            "default login anon password none\n")
    netrc_path = f.name
n = netrc.netrc(netrc_path)
print(n.authenticators("example.com"))
print(n.authenticators("other.example"))
os.unlink(netrc_path)

# selectors over socketpair
left, right = socket.socketpair()
sel = selectors.DefaultSelector()
sel.register(left, selectors.EVENT_READ)
right.sendall(b"hi")
events = sel.select(timeout=1)
print(len(events), events[0][0].fd == left.fileno(),
      bool(events[0][1] & selectors.EVENT_READ))
sel.unregister(left)
sel.close()
left.close()
right.close()

