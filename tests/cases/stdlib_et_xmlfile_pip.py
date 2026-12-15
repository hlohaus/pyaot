import io

from et_xmlfile import xmlfile
from xml.etree.ElementTree import Element

out = io.BytesIO()
with xmlfile(out) as xf:
    with xf.element("root", {"a": "1&2"}):
        xf.write("hi <there>")
        with xf.element("child", {"x": "1"}):
            xf.write("text")
        e = Element("sub", {"k": "v"})
        e.text = "t"
        xf.write(e)
print(out.getvalue().decode())

out = io.BytesIO()
with xmlfile(out) as xf:
    with xf.element("{urn:x}root", nsmap={"": "urn:x",
                                          "p": "urn:y"}):
        with xf.element("{urn:y}child"):
            xf.write("x")
        e = Element("{urn:x}sub")
        e.text = "t"
        xf.write(e)
print(out.getvalue().decode())

import pip

print(isinstance(pip.__version__, str), callable(pip.main))
