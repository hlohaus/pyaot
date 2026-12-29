"""isinstance() of an Optional parameter that is None."""
from typing import Any, Dict, Optional
def ev(cond: str, quota: Optional[Dict[str, Any]] = None) -> Any:
    if quota is None:
        quota = {}
    return quota.get("a", 0)
def two(quota: Optional[dict[str, Any]], n: int) -> Any:
    q = quota or {}
    return q.get("a", n)
def iso(q: Any) -> Any:
    if isinstance(q, dict):
        return q.get("a", 1)
    return "no dict"
def isod(q: Optional[dict[str, Any]]) -> Any:
    if not isinstance(q, dict):
        return "no dict"
    return q.get("a", 1)
def isot(q: Optional[dict[str, Any]]) -> Any:
    return q.get("a", 1) if isinstance(q, dict) else "no dict"
def isl(q: Optional[list[int]], s: Optional[str]) -> Any:
    return isinstance(q, list), isinstance(s, str), isinstance(q, (list, tuple)), type(q) is list
class Base:
    pass
class Child(Base):
    name = "child"
def cls(x: Optional[Base], e: Optional[ValueError] = None) -> Any:
    return isinstance(x, Child), isinstance(x, Base), isinstance(x, (Child, str)), isinstance(x, object), isinstance(e, Exception)
def narrow(x: Optional[Base]) -> str:
    if isinstance(x, Child):
        return x.name
    return "other"
def text(b: Optional[bytes], t: Optional[tuple[int, str]], z: Optional[set[str]]) -> Any:
    return isinstance(b, bytes), isinstance(t, tuple), isinstance(z, set), isinstance(b, (bytes, bytearray))
def main() -> None:
    print(cls(None), cls(Base()), cls(Child(), ValueError("x")), narrow(None), narrow(Child()), narrow(Base()))
    print(text(None, None, None), text(b"", (1, "a"), set()), isl([], ""), isod({}))
    quota: Optional[dict[str, Any]] = None
    print(ev("x", quota), two(quota, 5), iso(quota), isod(quota), isot(quota), isl(None, None), isl([1], "s"))
    print(isod({"a": 2}), isot({"a": 3}))
main()
