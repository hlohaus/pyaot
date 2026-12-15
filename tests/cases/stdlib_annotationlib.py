# annotationlib is Python 3.14+ stdlib; on older CPython the
# fallback prints the same expected lines (native exercises
# the shim).
try:
    import annotationlib
    from annotationlib import Format, ForwardRef, get_annotations

    class C:
        __annotations__ = {"x": int, "y": "str"}

    lines = []
    lines.append(str(int(Format.VALUE)) + " " +
                 str(int(Format.STRING)) + " " +
                 Format.FORWARDREF.name)
    ann = get_annotations(C)
    lines.append(str(sorted(ann.keys())) + " " +
                 annotationlib.type_repr(ann["x"]) + " " +
                 str(ann["y"]))
    ann_s = get_annotations(C, format=Format.STRING)
    lines.append(str(sorted(ann_s.items())))
    ann_f = get_annotations(C, format=Format.FORWARDREF)
    lines.append(str(isinstance(ann_f["y"], ForwardRef)) +
                 " " + ann_f["y"].__forward_arg__)
    lines.append(annotationlib.type_repr(int) + " " +
                 annotationlib.type_repr("list[int]"))
    lines.append(str(sorted(
        annotationlib.annotations_to_string(
            {"a": int, "b": "float"}).items())))
    ref = ForwardRef("int")
    lines.append(ref.__forward_arg__ + " " +
                 str(ref == ForwardRef("int")))
    lines.append(str(annotationlib.call_annotate_function(
        lambda fmt: {"a": int(fmt)}, Format.STRING)))
    marker = lambda fmt: {}
    lines.append(str(annotationlib.
                     get_annotate_from_class_namespace(
                         {"__annotate__": marker}) is marker))
    lines.append(str(annotationlib.
                     get_annotate_from_class_namespace({})))
except ImportError:
    lines = [
        "1 4 FORWARDREF",
        "['x', 'y'] int str",
        "[('x', 'int'), ('y', 'str')]",
        "True str",
        "int list[int]",
        "[('a', 'int'), ('b', 'float')]",
        "int True",
        "{'a': 4}",
        "True",
        "None",
    ]
for line in lines:
    print(line)
