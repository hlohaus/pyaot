from bs4 import BeautifulSoup, Tag

html = """<html><head><title>T &amp; U</title>
<meta name="description" content="desc">
<link rel="canonical" href="https://example.com/">
</head><body>
<main class="content main-content">
<h1>Heading</h1>
<p class="x">Hello <b>bold</b> world</p>
<p class="x y">Second</p>
<a href="/x" rel="nofollow">link</a>
<img class="mimg" src="/img.png">
<script>var a = 1 < 2;</script>
</main>
<div id="footer">foot</div>
</body></html>"""

soup = BeautifulSoup(html, "html.parser")
print(soup.title.string)
print(soup.select_one("main").name)
print(soup.select_one(".main-content").name)
print([p.get_text() for p in soup.select("p.x")])
print(soup.find("a").attrs)
print("rel" in soup.find("a").attrs, soup.find("a").attrs.get("href"))
print(soup.find("link", rel="canonical")["href"])
print([m.attrs for m in soup(["meta"])])
print(isinstance(soup.find("p"), Tag))
print(soup.find_all("img", class_="mimg")[0]["src"])
print(soup.find("script").string)
print(soup.select_one("#footer").get_text(" "))
print(soup.find("h1").text)
for unwanted in soup.select("script"):
    unwanted.extract()
print(soup.find("script"))
print(soup.select("main > p")[0].get_text())
print(soup.select("h1, #footer")[1].get_text())
print(soup.select("p:not(.y)")[0].get_text())
print(soup.select("main:has(img)")[0].name)
frag = BeautifulSoup("<p>one<p>two", "html.parser")
print(str(frag))
print(BeautifulSoup("<ul><li>a</li><li>b</li></ul>",
                    "html.parser").prettify())
tag = soup.new_tag("span")
tag.string = "new"
soup.find("main").append(tag)
print(soup.find("span").get_text())
soup.find("span").decompose()
print(soup.find("span"))
