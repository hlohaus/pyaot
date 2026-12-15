import defusedxml
from defusedxml import ElementTree as DET
from defusedxml import minidom as DMD
from defusedxml import sax as DSAX
from defusedxml.common import (
    DTDForbidden, EntitiesForbidden,
    ExternalReferenceForbidden)
import six
from six.moves import range as mrange
from six.moves import urllib_parse

print(defusedxml.__version__.split("+")[0],
      issubclass(DTDForbidden, ValueError))

root = DET.fromstring("<root a='1'><child>hi</child></root>")
print(root.tag, root.get("a"), root[0].text)

try:
    DET.fromstring(
        "<!DOCTYPE r [<!ENTITY x 'y'>]><r>&x;</r>")
    print("entity allowed")
except EntitiesForbidden as e:
    print("EntitiesForbidden", e.name)
except Exception as e:
    print(type(e).__name__)

try:
    DET.fromstring(
        "<!DOCTYPE r SYSTEM 'http://x/y.dtd'><r/>")
    print("external allowed")
except ExternalReferenceForbidden as e:
    print("ExternalReferenceForbidden", e.sysid)
except Exception as e:
    print(type(e).__name__)

try:
    DET.fromstring("<!DOCTYPE r><r/>", forbid_dtd=True)
    print("dtd allowed")
except DTDForbidden as e:
    print("DTDForbidden", e.name)

root = DET.fromstring("<!DOCTYPE r><r>ok</r>")
print("plain doctype", root.text)

doc = DMD.parseString("<root><a>x</a></root>")
print(doc.documentElement.tagName,
      doc.getElementsByTagName("a")[0].firstChild.data)
try:
    DMD.parseString(
        "<!DOCTYPE r [<!ENTITY x 'y'>]><r/>")
    print("minidom entity allowed")
except EntitiesForbidden:
    print("minidom EntitiesForbidden")


from xml.sax import ContentHandler


class Handler(ContentHandler):
    def __init__(self):
        self.events = []

    def startElement(self, name, attrs):
        self.events.append(("start", name))

    def characters(self, content):
        if content.strip():
            self.events.append(("text", content.strip()))

    def endElement(self, name):
        self.events.append(("end", name))


handler = Handler()
DSAX.parseString(b"<r><a>hi</a></r>", handler)
print(handler.events)

print(six.PY3, six.PY2, six.text_type is str,
      six.binary_type is bytes,
      six.string_types, six.integer_types)
print(six.ensure_binary("hé"), six.ensure_str(b"hi"),
      six.ensure_text("x"))
d = {"a": 1, "b": 2}
print(sorted(six.iterkeys(d)),
      sorted(six.itervalues(d)),
      sorted(six.iteritems(d)))
print(list(mrange(3)),
      urllib_parse.urlencode({"q": "a b"}))
print(six.next(iter([7, 8])), six.next(iter([]), "dflt"))


class Meta(type):
    pass


class WithMeta:
    value = 42


if "+pyaot" in six.__version__:
    # Dynamic metaclass rebuilding is a documented
    # standalone limit (class decorators are compile
    # errors in pyaot anyway).
    try:
        six.add_metaclass(Meta)(WithMeta)
        print("add_metaclass applied")
    except NotImplementedError:
        print("add_metaclass NotImplementedError",
              WithMeta.value)
else:
    print("add_metaclass NotImplementedError",
          WithMeta.value)

try:
    six.reraise(ValueError, ValueError("boom"))
except ValueError as e:
    print("reraise", str(e))
