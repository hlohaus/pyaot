# re with bytes patterns and subjects (ASCII classes, byte-oriented).
import re

print(re.search(rb"(\d+)", b"abc123def").group(1))
print(re.match(rb"a+", b"aaab").group())
print(re.match(rb"a+", b"baaa"))
print(re.fullmatch(rb"a.c", b"abc").group())
print(re.fullmatch(rb"a.c", b"abcd"))

pat = re.compile(rb"(?P<w>[a-z]+)-(\d+)")
m = pat.search(b"xx hello-42 yy")
print(m.group(0), m.group("w"), m.group(2), m.groups(), m.groupdict())
print(m.span(), m.start(2), m.end(2), m[1], m["w"])
print(pat.pattern, pat.flags, pat.groups, pat.groupindex)
print(m.re.pattern, m.string, m.pos, m.endpos, m.lastindex, m.lastgroup)
print(repr(pat), repr(m))

print(pat.findall(b"a-1 b-2 c-3"))
print(re.findall(rb"\d+", b"a1 b22 c333"))
print(re.findall(rb"(\w)(\d)", b"a1 b2"))
for mm in re.finditer(rb"\d+", b"x10 y200 z3"):
    print(mm.group(), mm.span())

print(re.sub(rb"\d+", b"#", b"a1b22c333"))
print(re.sub(rb"(\w+)@(\w+)", rb"\2@\1", b"user@host"))
print(re.subn(rb"a", b"b", b"banana"))
print(re.sub(rb"a", b"b", b"banana", count=2))
print(pat.sub(rb"[\g<w>]", b"hi-7 yo-8"))
print(re.split(rb"[,;]\s*", b"a, b;c,  d"))
print(re.split(rb"(\d+)", b"a1b22c"))
print(re.split(rb",", b"a,b,c", maxsplit=1))
print(re.escape(b"a.b*c (d)"))

# flags: inline and argument, ASCII classes on bytes
print(re.search(rb"abc", b"xxABCxx", re.IGNORECASE).group())
print(re.compile(rb"(?i)abc").search(b"ABC").group())
print(re.compile(rb"a", re.IGNORECASE | re.DOTALL).flags)
print(re.compile(rb"(?a)a").flags)
print(re.findall(rb"\w+", b"hi_there you!"))
print(re.findall(rb"[^a-z]+", b"abc123def"))
print(re.search(rb"^b", b"a\nb", re.MULTILINE).span())
print(re.search(rb"a.b", b"a\nb", re.DOTALL).group())
print(re.search(rb"a b", b"ab", re.VERBOSE).group())

# NUL and high bytes in pattern and subject
print(re.search(rb"\x00\xff", b"x\x00\xffy").span())
print(re.search(b"\x00", b"a\x00b").group())
print(re.findall(rb"[\x80-\xff]+", b"a\x80\xff\x81b"))
print(re.sub(rb"\x00", b"0", b"a\x00b\x00c"))
print(re.search(rb".", b"\xff").group())

# unmatched groups, defaults, expand
m2 = re.search(rb"(a)|(b)", b"b")
print(m2.groups(), m2.groups(b"-"))
m3 = re.search(rb"(?P<x>a)|(?P<y>b)", b"b")
print(m3.groupdict(), m3.groupdict(b"-"))
print(pat.search(b"key-99").expand(rb"<\1=\2>"))

# pos/endpos on pattern methods
print(pat.search(b"a-1 b-2", 4).group())
print(pat.match(b"zz a-1", 3).group())
print(re.compile(rb"\d+").findall(b"a1 b2 c3", 3))

# callable replacement: named function and lambda
def up(match):
    return match.group(1).upper()


print(re.sub(rb"([a-z]+)", up, b"hi there"))
print(re.sub(rb"([a-z]+)", lambda match: match.group(1)[::-1], b"abc def"))
print(pat.sub(lambda match: match.group(2) + b"!", b"x-1 y-2"))

# bytearray subject
print(re.search(rb"\d+", bytearray(b"n=42")).group())

# mixed str/bytes raises TypeError like CPython (catchable)
try:
    re.search(rb"a", "a")
except TypeError as e:
    print("TypeError", e)
try:
    re.search("a", b"a")
except TypeError as e:
    print("TypeError", e)
try:
    pat.search("a-1")
except TypeError as e:
    print("TypeError", e)
try:
    re.compile(rb"a", re.UNICODE)
except ValueError as e:
    print("ValueError", e)
