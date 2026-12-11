import urllib.parse
from urllib.error import URLError
from urllib.parse import (parse_qs, parse_qsl, quote, quote_plus,
                          unquote, unquote_plus, urlencode, urljoin,
                          urlparse, urlsplit, urlunparse)
from urllib.request import Request

for url in ["http:example.com", "http://user:pass@host:8080/p?q#f",
            "//example.com/p", "mailto:a@b", "ftp://h/p;params?q",
            "http://[::1]:80/p"]:
    print(urlsplit(url))
    print(urlparse(url))
print(urljoin("http://a/b/c/d?q", "../e"))
print(urljoin("http://a/b/c/d?q", "//x/y"))
print(urljoin("http://a/b/c/d?q", "?z"))
print(urljoin("http://a/b/c/d?q", "#f"))
print(urljoin("http://a/b/c/", "e"))
print(urljoin("http://a", "e"))
print(parse_qs("a=1&a=2&b=&c"))
print(parse_qs("a=1&b=", keep_blank_values=True))
print(parse_qsl("a=1;b=2", separator=";"))
print(quote("a b/c~d"), quote_plus("a b+c"), unquote("%41%zz%4"),
      unquote_plus("a+b%2Bc"))
print(urlencode({"a": "1 2", "b": "x&y"}))
print(urlunparse(("http", "h", "/p", "params", "q", "f")))
r = urlparse("http://user:pass@host:8080/p")
print(r.hostname, r.port, r.username, r.password, r[0], list(r),
      r.geturl(), len(r))
print(urlsplit("http://h/p")._replace(path="/q"))
req = Request("https://example.com/x?y=1", headers={"X-Test": "v"})
print(req.get_method(), req.host, req.type, req.selector,
      req.get_header("X-test"), req.has_header("X-test"))
print(urllib.parse.quote("a b"))
try:
    raise URLError("boom")
except URLError as e:
    print("URLError:", e)
