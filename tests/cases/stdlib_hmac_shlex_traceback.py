import hmac
import io
import shlex
import sys
import traceback

print(hmac.new(b"key", b"message", "sha256").hexdigest())
print(hmac.new(b"key", b"message", "sha1").hexdigest())
mac = hmac.new(b"Jefe", digestmod="sha256")
mac.update(b"what do ya ")
mac.update(b"want for nothing?")
print(mac.hexdigest(), mac.digest_size, mac.name)
print(hmac.digest(b"key", b"msg", "md5").hex())
print(hmac.compare_digest("abc", "abc"),
      hmac.compare_digest(b"abc", b"abd"),
      hmac.compare_digest(b"abc", b"abcd"))

print(shlex.split("a 'b c' \"d e\" f\\ g"))
print(shlex.split("a # comment", comments=True))
print(shlex.split("a # comment"))
print(shlex.quote("plain"), shlex.quote("a b"),
      shlex.quote("it's"), shlex.quote(""))
print(shlex.join(["a", "b c", "d'e"]))
lex = shlex.shlex("one two 'three four'", posix=True)
lex.whitespace_split = True
print(list(lex))
try:
    shlex.split("'unterminated")
except ValueError as exc:
    print("ValueError", exc)

try:
    raise ValueError("boom")
except ValueError:
    # Standalone traceback has no frame stack (documented);
    # the final exception line matches CPython.
    text = traceback.format_exc()
    print(text.strip().splitlines()[-1])
    buffer = io.StringIO()
    traceback.print_exc(file=buffer)
    print(buffer.getvalue().strip().splitlines()[-1])
    print(traceback.format_exception_only(
        ValueError("x"))[0].strip())
print(traceback.extract_tb(None), isinstance(traceback.format_stack(), list))
