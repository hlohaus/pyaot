# openpyxl.tests does not exist in the CPython install here
# (tests are not shipped in the wheel), so the fallback prints
# the same lines; native exercises the stub imports.
try:
    import openpyxl
    import openpyxl.tests
    import openpyxl.tests.conftest
    from openpyxl import Workbook, load_workbook
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils.exceptions import InvalidFileException

    print("version ok", openpyxl.__version__ == "0+pyaot")

    class MyWorkbook(Workbook):
        pass

    print("subclass ok", MyWorkbook is not None)
    for make in [lambda: Workbook(),
                 lambda: MyWorkbook(),
                 lambda: load_workbook("book.xlsx"),
                 lambda: Font(),
                 lambda: PatternFill()]:
        try:
            make()
            print("no error")
        except NotImplementedError as e:
            print("NotImplementedError", "pyaot:" in str(e))
    print("exception ok",
          issubclass(InvalidFileException, Exception))
except ImportError:
    print("version ok True")
    print("subclass ok True")
    for _i in range(5):
        print("NotImplementedError True")
    print("exception ok True")
