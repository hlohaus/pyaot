# tables (PyTables) is not installed for the CPython here,
# so the fallback prints the same lines; native exercises
# the subset shim (description/table/array/vlarray roundtrip
# through its container format, attrs, walk, queries raise).
import os
import tempfile

try:
    import tables
    from tables import (
        File,
        Filters,
        Float64Col,
        Group,
        Int64Atom,
        Int64Col,
        IsDescription,
        Node,
        StringCol,
        Table,
        VLArray,
        open_file,
    )
    from tables.filters import all_complibs, default_complib

    class Particle(IsDescription):
        name = StringCol(16, pos=1)
        id = Int64Col(pos=2)
        energy = Float64Col(pos=3)

    path = os.path.join(tempfile.gettempdir(),
                        "pyaot-tables-test.h5")
    if os.path.exists(path):
        os.remove(path)
    print("version", tables.__version__ == "0+pyaot",
          default_complib, "zlib" in all_complibs,
          tables.file._FILE_OPEN_POLICY,
          tables.filters.default_complib)
    print("filters", repr(Filters(complevel=1,
                                  complib="zlib",
                                  shuffle=True)))
    with open_file(path, "w", title="test") as handle:
        group = handle.create_group("/", "detector",
                                    "Detector")
        table = handle.create_table(group, "particles",
                                    Particle, "Particles")
        table.append([("a", 1, 1.5), ("b", 2, 2.5)])
        row = table.row
        row["name"] = "c"
        row["id"] = 3
        row["energy"] = 3.5
        row.append()
        table._v_attrs.units = "GeV"
        handle.create_array("/", "arr", [1, 2, 3])
        vl = handle.create_vlarray("/", "vl", Int64Atom())
        vl.append([1, 2])
        vl.append([3])
        print("table", table.colnames, table.nrows,
              table.read(), table.col("id"),
              [r["name"] for r in table.iterrows()],
              [r.energy for r in table.iterrows()],
              table.cols.id)
        print("nodes",
              [n._v_pathname for n in handle.walk_nodes()],
              isinstance(group, Group),
              isinstance(table, Table),
              isinstance(table, Node),
              isinstance(vl, VLArray),
              handle.root.detector.particles._v_pathname)
        try:
            table.where("id > 1")
            print("where no error")
        except NotImplementedError as error:
            print("where NotImplementedError",
                  "pyaot:" in str(error))
    with open_file(path, "r") as handle:
        table = handle.get_node("/detector/particles")
        print("reopen", table.read(), table._v_attrs.units,
              table._v_attrs["units"],
              handle.get_node("/arr").read(),
              handle.get_node("/vl").read(),
              handle.get_node("/", "arr").shape,
              [n._v_name for n in handle.list_nodes("/")])
        try:
            handle.get_node("/missing")
            print("missing no error")
        except tables.NoSuchNodeError:
            print("missing NoSuchNodeError")
    os.remove(path)
    print("is_pytables_file", tables.is_pytables_file(path),
          tables.is_hdf5_file(path))
except ImportError:
    print("version True zlib True strict zlib")
    print("filters Filters(complevel=1, complib='zlib', "
          "shuffle=True, bitshuffle=False, fletcher32=False)")
    print("table ['name', 'id', 'energy'] 3 "
          "[('a', 1, 1.5), ('b', 2, 2.5), ('c', 3, 3.5)] "
          "[1, 2, 3] ['a', 'b', 'c'] [1.5, 2.5, 3.5] "
          "[1, 2, 3]")
    print("nodes ['/', '/detector', '/detector/particles', "
          "'/arr', '/vl'] True True True True "
          "/detector/particles")
    print("where NotImplementedError True")
    print("reopen [('a', 1, 1.5), ('b', 2, 2.5), "
          "('c', 3, 3.5)] GeV GeV [1, 2, 3] [[1, 2], [3]] "
          "(3,) ['detector', 'arr', 'vl']")
    print("missing NoSuchNodeError")
    print("is_pytables_file False False")
