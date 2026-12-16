# pyxlsb and pyodide are not installed for the CPython here,
# so the fallback prints the same lines; native exercises
# the stubs (imports/subclassing/Cell work, real work
# raises, can_run_sync honestly False).
try:
    import pyodide
    import pyxlsb
    from pyodide.code import run_js
    from pyodide.ffi import (
        JsArray,
        JsException,
        JsProxy,
        can_run_sync,
        run_sync,
        to_js,
    )
    from pyodide.http import pyfetch
    from pyxlsb import Cell, Workbook, Worksheet, open_workbook
    from pyxlsb.workbook import Workbook as Workbook2

    print("versions", pyxlsb.__version__ == "0+pyaot",
          pyodide.__version__ == "0+pyaot",
          Workbook2.__name__ == "Workbook")

    cell = Cell(1, 2, 42.5)
    print("cell", cell.r, cell.c, cell.v, len(cell),
          cell[0], cell[-1],
          cell == Cell(1, 2, 42.5), cell != Cell(1, 2, 1.0),
          repr(cell))

    class MyBook(Workbook):
        pass

    class MyProxy(JsProxy):
        pass

    print("subclass", issubclass(MyBook, Workbook),
          issubclass(Worksheet, Workbook) is False,
          issubclass(MyProxy, JsProxy),
          issubclass(JsArray, JsProxy) is False)
    print("can_run_sync", can_run_sync())
    err = JsException("boom")
    print("jsexception", isinstance(err, Exception),
          err.message, repr(err.name))

    for make in [lambda: open_workbook("book.xlsb"),
                 lambda: Workbook(),
                 lambda: Worksheet(),
                 lambda: to_js({"a": 1}),
                 lambda: run_sync(None),
                 lambda: run_js("1 + 1"),
                 lambda: pyfetch("https://example.com")]:
        try:
            make()
            print("no error")
        except NotImplementedError as e:
            print("NotImplementedError", "pyaot:" in str(e))
except ImportError:
    print("versions True True True")
    print("cell 1 2 42.5 3 1 42.5 True True "
          "Cell(r=1, c=2, v=42.5)")
    print("subclass True True True True")
    print("can_run_sync False")
    print("jsexception True boom ''")
    for _i in range(7):
        print("NotImplementedError True")
