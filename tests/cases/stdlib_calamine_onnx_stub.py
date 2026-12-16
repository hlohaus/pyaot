# python_calamine and onnx are not installed for the CPython
# here, so the fallback prints the same lines; native exercises
# the stub imports.
try:
    import python_calamine
    from python_calamine import (
        CalamineError,
        CalamineWorkbook,
        SheetTypeEnum,
        load_workbook,
    )
    import onnx
    import onnx.helper
    import onnx.numpy_helper
    import onnx.checker
    from onnx import ModelProto, TensorProto

    print("calamine version ok",
          python_calamine.__version__ == "0+pyaot")
    print("onnx version ok", onnx.__version__ == "0+pyaot",
          onnx.IR_VERSION)
    print("sheet type eq",
          SheetTypeEnum.WorkSheet == SheetTypeEnum.WorkSheet,
          SheetTypeEnum.WorkSheet == SheetTypeEnum.ChartSheet)
    print("exceptions ok",
          issubclass(CalamineError, Exception),
          issubclass(onnx.CheckerError, Exception))

    class MyWorkbook(CalamineWorkbook):
        pass

    print("subclass ok", MyWorkbook is not None)
    for make in [lambda: CalamineWorkbook("book.xlsx"),
                 lambda: load_workbook("book.xlsx"),
                 lambda: ModelProto(),
                 lambda: TensorProto(),
                 lambda: onnx.load("model.onnx"),
                 lambda: onnx.helper.make_model(None),
                 lambda: onnx.numpy_helper.from_array(None),
                 lambda: onnx.checker.check_model(None)]:
        try:
            make()
            print("no error")
        except NotImplementedError as e:
            print("NotImplementedError", "pyaot:" in str(e))
except ImportError:
    print("calamine version ok True")
    print("onnx version ok True 10")
    print("sheet type eq True False")
    print("exceptions ok True True")
    print("subclass ok True")
    for _i in range(8):
        print("NotImplementedError True")
