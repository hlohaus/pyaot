# yarl shim: URL parsing/manipulation diffed against real yarl.
from yarl import URL, query_to_pairs

u = URL("https://user:pass@Example.COM:8443/a/b.txt"
        "?x=1&x=2&y=hello world#frag")
print(u)
print(repr(u))
print(u.scheme, u.host, u.port, u.path, u.fragment)
print(u.user, u.password, u.authority)
print(u.name, u.suffix, u.parent, u.parts)
print(u.is_absolute(), u.is_default_port(), u.origin())
print(list(u.query.items()), u.query.get("x"),
      u.query.getall("x"), u.query["y"], "x" in u.query,
      len(u.query), list(u.query))
print(repr(u.query))
print(u.query_string, u.raw_query_string, u.path_qs)
print(u.with_scheme("http"))
print(u.with_host("other.com"), u.with_port(80),
      u.with_port(None))
print(u.with_path("/c"), u.with_query({"a": "1", "b": "2"}),
      u.with_query("a=1"), u.with_query(None))
print(u.with_fragment("z"), u.with_fragment(None))
print(u.with_user("bob"), u.with_password("pw"))
print(u.update_query({"z": "9"}), u.update_query(x="9"))
print(u.without_query_params("x"))
print(u.joinpath("c", "d"), u / "c")
try:
    u.joinpath("/abs")
except ValueError as e:
    print("ValueError", e)
print(URL("/rel/path?x=1"), URL("/rel").is_absolute(),
      URL("rel"))
print(URL.build(scheme="https", host="example.com", port=8443,
                path="/a", query={"x": "1"}, fragment="f",
                user="u", password="p"))
print(URL("http://example.com"), URL("http://example.com").path,
      URL("http://example.com").port,
      URL("http://example.com").is_default_port())
print(URL("http://example.com:80/"),
      URL("http://example.com:80/").port)
print(URL("http://example.com/a b"),
      URL("http://example.com/a%20b").path,
      URL("http://example.com/a%20b").raw_path)
print(URL("http://example.com/?q=a+b").query.get("q"),
      URL("http://example.com/?q=a%20b").query_string)
print(URL("http://a.com/") == URL("http://a.com/"),
      URL("http://a.com/") == "http://a.com/",
      hash(URL("http://a.com/")) == hash(URL("http://a.com/")))
print(URL("mailto:user@example.com"),
      URL("mailto:user@example.com").path)
print(URL("http://[::1]:8080/a").host,
      URL("http://[::1]:8080/a").port,
      URL("http://[::1]:8080/a"))
print(repr(URL("")), URL("").is_absolute())
print(URL("http://example.com/a/../b"),
      URL("http://example.com/a/./b"))
print(URL("http://example.com/dir/").join(URL("file")),
      URL("http://example.com").join(URL("/a?b=1")))
print(query_to_pairs("a=1&b=2"))
print(URL("http://e.com/a").with_name("b.txt"),
      URL("http://e.com/a.txt").with_suffix(".md"),
      URL("http://e.com/a.tar.gz").suffixes)
print(URL("ws://e.com").port, URL("ftp://e.com").port,
      URL("custom://e.com").port)
proxy = URL("http://proxy.example:3128")
print(proxy.scheme, proxy.host, proxy.port, str(proxy))
