# Subclassing a foreign (non-shim) class requires --ffi; standalone
# this must be rejected with a line-numbered error.
# (collections.UserDict used to be the example here; it is now a
# standalone shim, so it compiles.)
import requests.auth


class C(requests.auth.AuthBase):
    pass


print(C)
