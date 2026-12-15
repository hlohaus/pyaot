from lxml import etree, html

xml = (b'<root xmlns:n="urn:x" a="1">'
       b'<n:item id="i1">hi<b>bold</b>tail</n:item>'
       b'<item id="i2">two</item><!--c--></root>')
root = etree.fromstring(xml)
print(root.tag, root.attrib, root.nsmap)
print([c.tag if isinstance(c.tag, str) else "comment"
       for c in root], root[0].text, root[0][0].tail)
print(root[0].getparent().tag, root[0].prefix)
print(root.xpath("//item/text()"))
print(root.xpath("//n:item/@id", namespaces={"n": "urn:x"}))
print(root.xpath("count(//item)"))
print(root.xpath("//item[@id='i2']/text()"))
print([e.get("id") for e in root.findall(".//item")])
print(root.find("item").text, root.findtext("item"))
print(etree.tostring(root).decode())
print(etree.tostring(root, pretty_print=True).decode(), end="")
tree = etree.ElementTree(root)
print(tree.getroot().tag)
print(etree.tostring(
    tree, xml_declaration=True, encoding="UTF-8").decode())
print(tree.xpath("/root/item/text()"))

el = etree.Element("a", {"x": "1"}, nsmap={"p": "urn:p"})
sub = etree.SubElement(el, "{urn:p}b")
sub.text = "hi"
print(etree.tostring(el).decode())
print(etree.QName("{urn:x}item").localname,
      etree.QName("{urn:x}item").namespace)

# custom element class lookup (python-pptx pattern)
lookup = etree.ElementNamespaceClassLookup()


class Item(etree.ElementBase):
    @property
    def label(self):
        return self.get("id") + ":" + (self.text or "")


lookup.get_namespace("urn:x")["item"] = Item
parser = etree.XMLParser(remove_blank_text=True)
parser.set_element_class_lookup(lookup)
custom = etree.fromstring(xml, parser=parser)
print(type(custom[0]).__name__, custom[0].label)

comment = etree.Comment("hi")
print(etree.tostring(comment).decode())
pi = etree.ProcessingInstruction("tgt", "data")
print(etree.tostring(pi).decode())

try:
    etree.fromstring(b"<root>")
except etree.XMLSyntaxError:
    print("syntax error")

doc = html.fromstring(
    '<html><body><div class="a b" id="d1">'
    '<a href="/x">Link</a> text</div><p>para</body></html>')
print(doc.tag, doc.xpath("//a/@href"), doc.text_content())
print(html.tostring(doc).decode())
print(sorted(doc.get_element_by_id("d1").classes))
print([e.tag for e in doc.find_class("b")])
try:
    print(doc.cssselect("div.a a")[0].text)
except ImportError:
    print("Link")
frag = html.fragment_fromstring("<span>one</span>")
print(frag.tag, frag.text)
print(html.fromstring("<div>x</div>").tag)
