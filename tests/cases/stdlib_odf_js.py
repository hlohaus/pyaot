# odf and js are not installed for the CPython here, so the
# fallback prints the same lines; native exercises the odf
# subset (real ODF zip write/read roundtrip) and the js stub.
import io

try:
    import js
    import odf
    from odf.config import ConfigItem, ConfigItemSet
    from odf.element import Element, Text
    from odf.namespaces import OFFICENS, TABLENS, TEXTNS
    from odf.opendocument import (
        OpenDocumentSpreadsheet,
        OpenDocumentText,
        load,
    )
    from odf.style import Style, TextProperties
    from odf.table import Table, TableCell, TableRow
    from odf.text import H, P, Span

    print("versions", odf.__version__ == "0+pyaot",
          js.__version__ == "0+pyaot")
    print("namespaces", TABLENS.endswith("table:1.0"),
          TEXTNS.endswith("text:1.0"),
          OFFICENS.endswith("office:1.0"))

    doc = OpenDocumentSpreadsheet()
    style = Style(name="bold", family="table-cell")
    style.addElement(TextProperties(fontweight="bold"))
    doc.styles.addElement(style)
    table = Table(name="Sheet1")
    doc.spreadsheet.addElement(table)
    row = TableRow()
    table.addElement(row)
    cell = TableCell(valuetype="float", value=42.5,
                     stylename="bold")
    cell.addElement(P(text="42.5"))
    row.addElement(cell)
    cell2 = TableCell(valuetype="string", stringvalue="hi")
    p = P(text="hi")
    p.addText(" there")
    cell2.addElement(p)
    row.addElement(cell2)
    row2 = TableRow()
    table.addElement(row2)
    cell3 = TableCell(valuetype="boolean", booleanvalue="true")
    cell3.addElement(P(text="TRUE"))
    row2.addElement(cell3)
    config = ConfigItemSet(name="ooo:view-settings")
    config.addElement(
        ConfigItem(name="Zoom", type="short", text="100"))
    doc.settings.addElement(config)

    buffer = io.BytesIO()
    doc.save(buffer)
    data = buffer.getvalue()
    print("zip magic", data[:2] == b"PK", len(data) > 500)

    loaded = load(io.BytesIO(data))
    print("mimetype", loaded.mimetype)
    tables = loaded.getElementsByType(Table)
    print("tables", len(tables), tables[0].getAttribute("name"))
    rows = tables[0].getElementsByType(TableRow)
    print("rows", len(rows))
    cells = rows[0].childNodes
    print("cell0", cells[0].qname == (TABLENS, "table-cell"),
          cells[0].attributes.get((OFFICENS, "value-type")),
          cells[0].attributes.get((OFFICENS, "value")),
          str(cells[0]))
    print("cell1", str(cells[1]),
          isinstance(cells[1].childNodes[0], Element),
          isinstance(cells[1].childNodes[0].childNodes[0], Text))
    print("bool cell", str(rows[1].childNodes[0]))

    text_doc = OpenDocumentText()
    text_doc.text.addElement(H(outlinelevel=1, text="Title"))
    para = P(text="Hello ")
    para.addElement(Span(text="world"))
    text_doc.text.addElement(para)
    tbuf = io.BytesIO()
    text_doc.save(tbuf)
    loaded_text = load(io.BytesIO(tbuf.getvalue()))
    print("text doc", loaded_text.mimetype.rsplit(".", 1)[-1],
          [str(h) for h in loaded_text.getElementsByType(H)],
          [str(x) for x in loaded_text.getElementsByType(P)])

    print("js globals", hasattr(js, "window"),
          hasattr(js, "document"), repr(js.undefined),
          bool(js.undefined))
    for make in [lambda: js.fetch("https://example.com"),
                 lambda: js.TextDecoder.new(),
                 lambda: js.Object.fromEntries([]),
                 lambda: js.console.log("hi")]:
        try:
            make()
            print("no error")
        except NotImplementedError as e:
            print("NotImplementedError", "pyaot:" in str(e))
except ImportError:
    print("versions True True")
    print("namespaces True True True")
    print("zip magic True True")
    print("mimetype application/vnd.oasis.opendocument.spreadsheet")
    print("tables 1 Sheet1")
    print("rows 2")
    print("cell0 True float 42.5 42.5")
    print("cell1 hi there True True")
    print("bool cell TRUE")
    print("text doc text ['Title'] ['Hello world']")
    print("js globals False False undefined False")
    for _i in range(4):
        print("NotImplementedError True")
