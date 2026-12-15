import unicodedata
from unicodedata import category, lookup, name, normalize

print(unicodedata.unidata_version)


def cps(text):
    # UTF-8 bytes: pyaot str is byte-oriented, so this is the
    # representation both runtimes agree on exactly.
    return list(text.encode())


# Basic properties across scripts and planes.
for ch in ["A", "a", "\u00e9", "\u0301", "\u03a9", "\u4e2d",
           "\U0001f600", " ", "\ud800", "\u0378", "\U0010ffff",
           "5", "\u00bd", "(", "\u05d0", "\u3042",
           "\uff21", "\u00a0"]:
    print(hex(ord(ch)), category(ch),
          unicodedata.bidirectional(ch),
          unicodedata.combining(ch),
          unicodedata.east_asian_width(ch),
          unicodedata.mirrored(ch),
          repr(unicodedata.decomposition(ch)),
          name(ch, "<none>"))

# Names: explicit, Hangul algorithmic, CJK/Khitan/Nushu
# algorithmic, and unnamed with/without a default.
for ch in ["\uac00", "\ud7a3", "\uc544", "\u3400", "\u9fff",
           "\U00020000", "\uf900", "\U0002f800",
           "\U00018b00", "\U0001b170"]:
    print(hex(ord(ch)), name(ch))
print(name("\ue000", None), name("\ue000", "private"))
try:
    name("\ue000")
except ValueError as exc:
    print("name ValueError", str(exc))

# Lookup: canonical (case-insensitive), algorithmic, aliases,
# named sequences, bytes, and failures.
for text in ["LATIN CAPITAL LETTER A",
             "latin small letter e with acute",
             "HANGUL SYLLABLE GA", "HANGUL SYLLABLE A",
             "CJK UNIFIED IDEOGRAPH-4E2D",
             "CJK UNIFIED IDEOGRAPH-03400",
             "KHITAN SMALL SCRIPT CHARACTER-18B00",
             "NUSHU CHARACTER-1B170",
             "BOM", "NBSP", "BYTE ORDER MARK", "BEL",
             "KEYCAP DIGIT ONE", "GRINNING FACE"]:
    print(text, cps(lookup(text)))
print(cps(lookup(b"LATIN CAPITAL LETTER Z")))
for text in ["NO SUCH CHARACTER XYZ", "CJK UNIFIED IDEOGRAPH-33FF",
             "HANGUL SYLLABLE", ""]:
    try:
        lookup(text)
        print(text, "unexpectedly found")
    except KeyError as exc:
        print("lookup KeyError", exc.args[0])

# digit / decimal / numeric, with and without defaults.
for ch in ["5", "\u0665", "\u00b2", "\u00bd", "\u216b",
           "\u56db", "a"]:
    print(ch.encode(), unicodedata.digit(ch, -1),
          unicodedata.decimal(ch, -1),
          unicodedata.numeric(ch, -1))
for func, label in [(unicodedata.digit, "digit"),
                    (unicodedata.decimal, "decimal"),
                    (unicodedata.numeric, "numeric")]:
    try:
        func("a")
    except ValueError as exc:
        print(label, "ValueError", str(exc))

# Normalization: all four forms, Hangul composition/decomposition,
# compatibility, composition exclusions, canonical ordering.
samples = ["\u00e9", "e\u0301", "\ufb03", "\u212b", "\u1e69",
           "\u00bd", "\u1100\u1161", "\uac00", "\u1100\u1161\u11a8",
           "\u0344", "\u2126", "a\u0315\u0300", "a\u0300\u0315",
           "\u00c5\u030a", "\u1f71", "\ufb00", "\u3300", ""]
for sample in samples:
    print(cps(sample),
          cps(normalize("NFC", sample)),
          cps(normalize("NFD", sample)),
          cps(normalize("NFKC", sample)),
          cps(normalize("NFKD", sample)),
          unicodedata.is_normalized("NFC", sample),
          unicodedata.is_normalized("NFD", sample),
          unicodedata.is_normalized("NFKC", sample),
          unicodedata.is_normalized("NFKD", sample))
try:
    normalize("XXX", "a")
except ValueError as exc:
    print("normalize ValueError", str(exc))
try:
    unicodedata.is_normalized("nfc", "a")
except ValueError as exc:
    print("is_normalized ValueError", str(exc))

# Argument validation mirrors CPython's TypeErrors.
for func, label in [(unicodedata.category, "category"),
                    (unicodedata.bidirectional, "bidirectional"),
                    (unicodedata.combining, "combining"),
                    (unicodedata.east_asian_width,
                     "east_asian_width"),
                    (unicodedata.mirrored, "mirrored"),
                    (unicodedata.decomposition, "decomposition")]:
    try:
        func("ab")
    except TypeError as exc:
        print(label, "TypeError", str(exc))
try:
    category(65)
except TypeError as exc:
    print("category int TypeError", str(exc))
try:
    name(65)
except TypeError as exc:
    print("name int TypeError", str(exc))
try:
    lookup(65)
except TypeError as exc:
    print("lookup int TypeError", str(exc))
try:
    normalize("NFC", 65)
except TypeError as exc:
    print("normalize int TypeError", str(exc))
