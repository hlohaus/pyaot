import zlib

data = b"hello hello hello world world" * 100
for level in (0, 1, 6, 9, -1):
    comp = zlib.compress(data, level)
    print(level, zlib.decompress(comp) == data, len(comp) < len(data))
print(zlib.compress(b"hello world", 0).hex())
print(zlib.compress(b"", 0).hex())
print(zlib.compress(b"", 6).hex())
for wbits in (-15, -9, 9, 15, 25, 31):
    comp = zlib.compress(data, 6, wbits)
    print(wbits, zlib.decompress(comp, wbits) == data)
print(zlib.decompress(zlib.compress(data), 47) == data)
print(zlib.decompress(zlib.compress(data, 6, 31), 47) == data)
print(zlib.crc32(b"hello"), zlib.crc32(b""))
print(zlib.crc32(b"world", zlib.crc32(b"hello ")))
print(zlib.adler32(b"hello"), zlib.adler32(b""))
print(zlib.adler32(b"world", zlib.adler32(b"hello ")))

co = zlib.compressobj(9)
parts = [co.compress(data[:100]), co.compress(data[100:]),
         co.flush(zlib.Z_SYNC_FLUSH), co.compress(b"tail"),
         co.flush()]
print(zlib.decompress(b"".join(parts)) == data + b"tail")
co = zlib.compressobj(6, zlib.DEFLATED, -15)
raw = co.compress(data) + co.flush()
print(zlib.decompress(raw, -15) == data)
co = zlib.compressobj(6, zlib.DEFLATED, 15, 8, 0, b"hello ")
with_dict = co.compress(b"hello hello hello") + co.flush()
print(zlib.decompressobj(15, b"hello ").decompress(with_dict))
try:
    zlib.decompress(with_dict)
except zlib.error as e:
    print("error", e)
for strategy in (zlib.Z_DEFAULT_STRATEGY, zlib.Z_FILTERED,
                 zlib.Z_HUFFMAN_ONLY, zlib.Z_RLE, zlib.Z_FIXED):
    co = zlib.compressobj(6, zlib.DEFLATED, 15, 8, strategy)
    comp = co.compress(data) + co.flush()
    print(strategy, zlib.decompress(comp) == data)
co = zlib.compressobj()
head = co.compress(b"abc")
clone = co.copy()
print(zlib.decompress(head + co.compress(b"def") + co.flush()))
print(zlib.decompress(head + clone.compress(b"xyz")
                      + clone.flush()))

comp = zlib.compress(data)
d = zlib.decompressobj()
out = []
for i in range(0, len(comp), 7):
    out.append(d.decompress(comp[i:i + 7]))
print(b"".join(out) == data, d.eof, d.unused_data)
d = zlib.decompressobj()
first = d.decompress(comp, 100)
rest = []
while d.unconsumed_tail:
    rest.append(d.decompress(d.unconsumed_tail, 100))
print(first + b"".join(rest) == data, d.eof)
d = zlib.decompressobj()
print(d.decompress(comp + b"trailing") == data, d.eof,
      d.unused_data)
print(d.decompress(b"more"), d.unused_data)
d = zlib.decompressobj()
d.decompress(comp[:10])
clone = d.copy()
print(clone.decompress(comp[10:]) == data, clone.eof)
print(d.flush(), d.eof)

for bad, wbits in ((b"garbage data here", 15),
                   (zlib.compress(data)[:10], 15),
                   (zlib.compress(b"hello")[:-1] + b"\x00", 15),
                   (b"not gzip data", 31)):
    try:
        zlib.decompress(bad, wbits)
        print("no error")
    except zlib.error as e:
        print("error", e)
try:
    zlib.compress(data, 10)
except zlib.error as e:
    print("error", e)
try:
    zlib.compressobj(6, zlib.DEFLATED, 7)
except ValueError as e:
    print("ValueError", e)
try:
    zlib.compress("hello")
except TypeError:
    print("TypeError")
co = zlib.compressobj()
co.flush()
try:
    co.compress(b"x")
except zlib.error as e:
    print("error", e)
big = bytes([i for i in range(256)]) * 400
print(zlib.decompress(zlib.compress(big, 9)) == big)
print(zlib.decompress(zlib.compress(big, 1)) == big)
