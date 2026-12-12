# --prewarm-code: snippet runs in a background thread of the
# embedded CPython (runner builds this case with
# --prewarm-code "result['answer'] = 6 * 7").  Under CPython
# there is no _pyaot_prewarm module, so fall back to computing
# inline; output must be identical either way.
import sys

pw = sys.modules.get("_pyaot_prewarm")
if pw is None:
    print("error", None)
    print("answer", 6 * 7)
else:
    pw.done.wait()
    print("error", pw.error)
    print("answer", pw.result.get("answer"))
