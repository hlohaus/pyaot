# scipy/numexpr/onnxruntime are stubs standalone (constructing/
# calling raises NotImplementedError); scipy and numexpr are not
# installed for CPython here, so the fallback prints the same
# lines.  Native exercises the stub imports.
try:
    import numexpr
    import onnxruntime
    import scipy
    import scipy.optimize
    import scipy.sparse
    import scipy.linalg
    import scipy.stats
    from onnxruntime import InferenceSession, SessionOptions
    from scipy.optimize import minimize
    from scipy.sparse import csr_matrix

    print("versions ok",
          scipy.__version__ == "0+pyaot",
          numexpr.__version__ == "0+pyaot",
          onnxruntime.__version__ == "0+pyaot")

    class MySession(InferenceSession):
        pass

    print("subclass ok", MySession is not None)
    for make in [lambda: minimize(lambda x: x),
                 lambda: csr_matrix((2, 2)),
                 lambda: scipy.stats.norm(),
                 lambda: numexpr.evaluate("1 + 2"),
                 lambda: numexpr.NumExpr("x + 1"),
                 lambda: InferenceSession("model.onnx"),
                 lambda: SessionOptions(),
                 lambda: onnxruntime.get_available_providers(),
                 lambda: MySession()]:
        try:
            make()
            print("no error")
        except NotImplementedError as e:
            print("NotImplementedError", "pyaot:" in str(e))

    try:
        raise scipy.linalg.LinAlgError("bad")
    except Exception:
        print("LinAlgError ok")
    try:
        raise onnxruntime.RuntimeException("bad")
    except Exception:
        print("RuntimeException ok")
    print("NumExprError ok",
          issubclass(numexpr.NumExprError, Exception))
except ImportError:
    print("versions ok True True True")
    print("subclass ok True")
    for _i in range(9):
        print("NotImplementedError True")
    print("LinAlgError ok")
    print("RuntimeException ok")
    print("NumExprError ok True")
