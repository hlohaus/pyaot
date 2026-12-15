import codecs
import encodings
from encodings.aliases import aliases

print(encodings.normalize_encoding(" UTF-8 "))
print(aliases["utf8"], aliases["latin1"], len(aliases) > 300)

for name in ("utf-8", "ascii", "latin-1", "cp1252", "utf-16",
             "utf-16-le", "utf-16-be", "utf-32", "iso8859-1",
             "koi8-r", "punycode", "idna", "unicode_escape"):
    info = encodings.search_function(name)
    print(name, info.name if info else None)

print(encodings.search_function("nope-xyz-123"))

print(codecs.encode("héllo", "utf-8"))
print(codecs.encode("héllo", "latin-1"))
print(codecs.encode("héllo", "cp1252"))
print(codecs.encode("héllo", "utf-16"))
print(codecs.encode("héllo", "utf-16-be"))
print(codecs.encode("héllo", "utf-32-le"))
print(codecs.decode(b"h\xe9llo", "latin-1"))
print(codecs.decode(b"\xff\xfeh\x00\xe9\x00", "utf-16"))
print(codecs.decode("héllo".encode("utf-8"), "utf-8-sig"))
print(codecs.encode("héllo", "punycode"))
print(codecs.decode(b"hllo-bpa", "punycode"))
print(codecs.encode("münchen.de", "idna"))
print(codecs.decode(b"xn--mnchen-3ya.de", "idna"))
print(codecs.encode("a\nbé", "unicode_escape"))
print(codecs.decode(b"a\\nb\\xe9", "unicode_escape"))
print(codecs.encode("€", "cp1252"))
print(codecs.decode(b"\x80", "cp1252"))
print(codecs.lookup("cp1252").name)
print(codecs.encode("héllo", "ascii", "replace"))
print(codecs.encode("héllo", "ascii", "ignore"))
try:
    codecs.encode("héllo", "ascii")
except UnicodeEncodeError as exc:
    print(type(exc).__name__)
try:
    codecs.lookup("nope-xyz-123")
except LookupError as exc:
    print("LookupError", exc)

import encodings.idna
import encodings.utf_8

print(encodings.utf_8.getregentry().name)
print(encodings.idna.getregentry().encode("héllo"))
