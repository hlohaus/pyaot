import xml.dom.minidom as minidom
import xml.parsers.expat as expat
import xml.sax
import xml.sax.saxutils as saxutils
from xml.sax.handler import ContentHandler

XML = ('<root version="1"><item id="a">one</item>'
       '<item id="b">two &amp; three</item></root>')


class Handler(ContentHandler):
    def __init__(self):
        self.events = []

    def startElement(self, name, attrs):
        self.events.append(
            ("start", name, sorted(attrs.items())))

    def endElement(self, name):
        self.events.append(("end", name))

    def characters(self, content):
        # expat may split character data at entities;
        # coalesce consecutive text events
        if content.strip():
            if self.events and self.events[-1][0] == "text":
                self.events[-1] = (
                    "text", self.events[-1][1] + content)
            else:
                self.events.append(("text", content))


handler = Handler()
xml.sax.parseString(XML, handler)
print(handler.events)

print(saxutils.escape("<a & b>"), saxutils.quoteattr('a"b'))

events = []


def on_start(name, attrs):
    events.append(("start", name, sorted(attrs.items())))


def on_end(name):
    events.append(("end", name))


def on_text(data):
    if data.strip():
        if events and events[-1][0] == "text":
            events[-1] = ("text", events[-1][1] + data)
        else:
            events.append(("text", data))


parser = expat.ParserCreate()
parser.StartElementHandler = on_start
parser.EndElementHandler = on_end
parser.CharacterDataHandler = on_text
parser.Parse(XML, True)
print(events)

try:
    expat.ParserCreate().Parse("<a><b></a>", True)
except expat.ExpatError:
    print("expat error")

doc = minidom.parseString(XML)
root = doc.documentElement
print(root.tagName, root.getAttribute("version"),
      root.hasAttribute("version"))
items = doc.getElementsByTagName("item")
print(len(items), [item.getAttribute("id") for item in items])
print(items[0].firstChild.data, items[1].firstChild.data)
print(root.toxml())

built = minidom.Document()
element = built.createElement("greeting")
element.setAttribute("lang", "en")
element.appendChild(built.createTextNode("hi <there>"))
built.appendChild(element)
print(built.documentElement.toxml())
print(element.firstChild.nodeType, element.nodeType)
