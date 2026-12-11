import requests
from requests.auth import AuthBase
class MyAuth(AuthBase):
    def __init__(self, token):
        self.token = token
    def __call__(self, r):
        r.headers["Authorization"] = "Bearer " + self.token
        return r
req = requests.Request("GET", "https://example.com/", auth=MyAuth("secret"))
prepared = req.prepare()
print(prepared.headers.get("Authorization"), isinstance(MyAuth("x"), AuthBase))

import unittest
class MyTest(unittest.TestCase):
    def test_add(self):
        self.assertEqual(1 + 1, 2)
    def test_fail(self):
        self.assertEqual(1, 2)
suite = unittest.TestSuite()
suite.addTest(MyTest("test_add"))
result = unittest.TestResult()
suite.run(result)
print(result.wasSuccessful(), result.testsRun)

import http.server
class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
    def log_message(self, format, *args):
        pass
print(issubclass(Handler, http.server.BaseHTTPRequestHandler), Handler.__name__)

from typing import TypedDict, Protocol, Generic, TypeVar
class Point(TypedDict, total=False):
    x: int
    y: int
p: Point = {"x": 1}
print(p, Point.__annotations__)
class Speaker(Protocol):
    def speak(self) -> str: ...
print(Speaker._is_protocol)
T = TypeVar("T")
class Box(Generic[T]):
    def __init__(self, value):
        self.value = value
print(Box(42).value, isinstance(Box(1), Box))

from dataclasses import dataclass
import collections
@dataclass
class Item(collections.UserDict):
    name: str = "thing"
    count: int = 3
it = Item()
print(it.name, it.count, it)
