# werkzeug shim subset: exceptions/abort, datastructures, utils,
# wrappers, routing, security; flask abort/send_from_directory
# raise werkzeug NotFound like real Flask.
import os
import tempfile

from werkzeug.exceptions import NotFound, HTTPException, abort
from werkzeug.utils import secure_filename
from werkzeug.datastructures import MultiDict, Headers
from werkzeug.wrappers import Response, Request
from werkzeug.routing import Map, Rule
from werkzeug.security import (generate_password_hash,
                               check_password_hash, safe_join)

e = NotFound()
print(e.code, e.name)
print(type(e).__name__, isinstance(e, HTTPException))
try:
    abort(404)
except NotFound as ex:
    print("caught", ex.code)
print(secure_filename("../../etc/passwd"),
      secure_filename("my file (1).txt"))
m = MultiDict([("a", "1"), ("a", "2")])
print(m["a"], m.getlist("a"), list(m.items(multi=True)))
h = Headers([("Content-Type", "text/html")])
print(h["content-type"], "Content-Type" in h)
r = Response("hi", status=201)
print(r.status_code, r.get_data(as_text=True), r.content_type)
req = Request({"REQUEST_METHOD": "GET", "PATH_INFO": "/x",
               "QUERY_STRING": "a=1&a=2",
               "HTTP_HOST": "example.com"})
print(req.method, req.path, req.args.getlist("a"), req.host)
url_map = Map([Rule("/", endpoint="index"),
               Rule("/user/<int:id>", endpoint="user")])
adapter = url_map.bind("example.com", path_info="/user/42")
print(adapter.match())
try:
    url_map.bind("example.com", path_info="/nope").match()
except NotFound:
    print("routing 404")
pw = generate_password_hash("secret", method="pbkdf2:sha256:1000")
print(check_password_hash(pw, "secret"),
      check_password_hash(pw, "wrong"))
base = tempfile.mkdtemp()
print(os.path.basename(safe_join(base, "a.txt")))
print(safe_join(base, "../etc/passwd"))

from flask import Flask, send_from_directory

app = Flask(__name__)
with app.test_request_context():
    try:
        send_from_directory(base, "missing.txt")
    except NotFound:
        print("flask send_from_directory NotFound")
