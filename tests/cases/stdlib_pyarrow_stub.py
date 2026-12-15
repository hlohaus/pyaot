# pyarrow is a stub standalone (constructing/calling raises
# NotImplementedError); it is not installed for CPython here,
# so the fallback prints the same lines.  Native exercises
# the stub imports.
try:
    import pyarrow
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    from pyarrow import Table, array, int64

    print("version ok", pyarrow.__version__ == "0+pyaot")

    class MyTable(Table):
        pass

    print("subclass ok", MyTable is not None)
    for make in [lambda: Table.from_pydict({"a": [1]}),
                 lambda: array([1, 2, 3]),
                 lambda: int64(),
                 lambda: pc.sum(array([1])),
                 lambda: pq.read_table("x.parquet"),
                 lambda: MyTable()]:
        try:
            make()
            print("no error")
        except NotImplementedError as e:
            print("NotImplementedError", "pyarrow" in str(e))

    try:
        raise pyarrow.ArrowInvalid("bad")
    except ValueError:
        print("ArrowInvalid is ValueError")
    try:
        raise pyarrow.ArrowKeyError("k")
    except KeyError:
        print("ArrowKeyError is KeyError")
    print("ArrowNotImplementedError ok",
          issubclass(pyarrow.ArrowNotImplementedError,
                     NotImplementedError))
except ImportError:
    print("version ok True")
    print("subclass ok True")
    for _i in range(6):
        print("NotImplementedError True")
    print("ArrowInvalid is ValueError")
    print("ArrowKeyError is KeyError")
    print("ArrowNotImplementedError ok True")
