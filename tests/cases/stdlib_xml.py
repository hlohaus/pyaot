import xml.etree.ElementTree as ET

FEED = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Example &amp; Feed</title>
    <link>https://example.com/</link>
    <atom:link href="https://example.com/feed" rel="self"/>
    <item id="1">
      <title>First</title>
      <description><![CDATA[Hello <world>]]></description>
      <guid>urn:1</guid>
    </item>
    <item id="2">
      <title>Second</title>
      <description>More &#8212; text</description>
    </item>
  </channel>
</rss>
"""

root = ET.fromstring(FEED)
print(root.tag, root.attrib)
channel = root.find("channel")
print(channel.findtext("title"))
atom_link = channel.find("{http://www.w3.org/2005/Atom}link")
print(atom_link.get("href"), atom_link.get("rel"))
items = channel.findall("item")
print(len(items), [item.get("id") for item in items])
print(items[0].findtext("title"),
      items[0].findtext("description"))
print(items[1].findtext("description"))
print(root.find(".//guid").text)
print([e.text for e in root.iter("title")])
print("".join(items[0].itertext()).strip().split())
print(channel.find("item[@id='2']/title").text)
print(channel.find("item[1]/title").text)
print(channel.find("missing", ) is None,
      channel.findtext("missing", "fallback"))

# Build + serialize.
doc = ET.Element("root", {"version": "1"})
child = ET.SubElement(doc, "child", {"name": "a&b"})
child.text = "text <here>"
ET.SubElement(doc, "empty")
print(ET.tostring(doc, encoding="unicode"))
print(ET.tostring(doc, encoding="utf-8",
                  xml_declaration=True).decode("utf-8"))
ET.indent(doc)
print(ET.tostring(doc, encoding="unicode"))
print(ET.tostring(doc, encoding="unicode", method="text"))

tree = ET.ElementTree(ET.fromstring("<a><b>1</b><b>2</b></a>"))
print(tree.getroot().tag,
      [b.text for b in tree.findall("b")])

try:
    ET.fromstring("<a><b></a>")
except ET.ParseError as exc:
    print("ParseError", exc)
try:
    ET.fromstring("<a>&undefined;</a>")
except ET.ParseError as exc:
    print("ParseError", exc)
try:
    ET.fromstring("not xml")
except ET.ParseError as exc:
    print("ParseError", exc)

commented = ET.fromstring(
    "<a><!-- hi --><b/></a>",
    parser=ET.XMLParser(
        target=ET.TreeBuilder(insert_comments=True)))
print(len(commented), commented[1].tag)
