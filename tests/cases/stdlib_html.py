import html
from html import escape, unescape
from html.parser import HTMLParser

print(html.escape('<a href="x">&\''))
print(escape("<b>", quote=False))
print(unescape("&amp; &lt; &#65; &#x42; &copy; &NotEqualTilde; "
               "&amp &unknown; &#128;"))


class P(HTMLParser):
    def handle_starttag(self, tag, attrs):
        print("start", tag, attrs)

    def handle_endtag(self, tag):
        print("end", tag)

    def handle_data(self, data):
        print("data", repr(data))

    def handle_comment(self, data):
        print("comment", data)


p = P()
p.feed('<p class="a&amp;b" disabled>Hi &amp; bye<br/><!--c-->'
       '<script>if (a<b) {}</script></p>')
p.close()
print(p.getpos())
