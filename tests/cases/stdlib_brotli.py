import brotli

data = b"hello hello hello, brotli world! " * 20
blob = brotli.compress(data, quality=5)
print(len(blob) < len(data), brotli.decompress(blob) == data)
print(brotli.compress(b"hello hello", quality=5).hex())
print(brotli.decompress(brotli.compress(b"", quality=5)))
print(brotli.decompress(
    brotli.compress(bytes(list(range(256))) * 4, quality=9))
    == bytes(list(range(256))) * 4)
print(brotli.MODE_GENERIC, brotli.MODE_TEXT, brotli.MODE_FONT)

c = brotli.Compressor(quality=5)
total = c.process(b"hello ") + c.process(b"world") + c.finish()
print(total.hex(), brotli.decompress(total))

d = brotli.Decompressor()
out = d.process(brotli.compress(b"xyz" * 50, quality=5))
print(out == b"xyz" * 50, d.is_finished())

try:
    brotli.decompress(b"not brotli at all")
except brotli.error:
    print("decompress error")
try:
    brotli.compress(b"x", quality=99)
except brotli.error:
    print("quality error")
try:
    brotli.compress(b"x", lgwin=5)
except brotli.error:
    print("lgwin error")
