import email
from email import policy
from email.header import Header, decode_header, make_header
from email.headerregistry import Address, Group
from email.message import EmailMessage, Message
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.parser import BytesParser, HeaderParser, Parser

print(policy.default, policy.SMTP, policy.HTTP,
      policy.compat32, policy.strict)
print(policy.default.clone(linesep="\r\n"),
      policy.default.max_line_length, policy.HTTP.max_line_length)

addr = Address("Kevin L", "kevin", "example.com")
print(addr, addr.addr_spec, repr(addr))
group = Group("Team", (addr, Address(username="b",
                                     domain="y.com")))
print(group, group.display_name, len(group.addresses))

msg = EmailMessage()
msg["From"] = "Kevin <kevin@example.com>"
msg["To"] = "b@y.com, C <c@z.com>"
msg["Subject"] = "Hello there"
msg["Date"] = "Tue, 14 Nov 2023 22:13:20 +0000"
msg["Message-ID"] = "<abc@example.com>"
msg.set_content("Hello body\nsecond line\n")
print(msg.as_string())
print(msg["From"].addresses[0].display_name,
      msg["From"].addresses[0].addr_spec)
print([a.addr_spec for a in msg["To"].addresses])
print(msg["Date"].datetime.isoformat(), str(msg["Message-ID"]))
print(repr(msg.get_content()), msg.get_content_type(),
      msg.get_content_charset(), msg.is_multipart())

parsed = Parser(policy=policy.default).parsestr(msg.as_string())
print(type(parsed).__name__, str(parsed["Subject"]),
      repr(parsed.get_content()))
print(parsed["From"].addresses[0].username,
      parsed.defects)

compat = Parser().parsestr(msg.as_string())
print(type(compat).__name__, repr(compat["Subject"]),
      repr(compat.get_payload()))

raw = ("From: a@x.com\nSubject: =?utf-8?q?caf=C3=A9?= time\n"
       "Content-Type: multipart/mixed; boundary=BB\n\n"
       "preamble\n--BB\nContent-Type: text/plain\n\none\n"
       "--BB\nContent-Type: text/html\n\n<b>two</b>\n"
       "--BB--\nepilogue\n")
multi = Parser(policy=policy.default).parsestr(raw)
print(str(multi["Subject"]), multi.is_multipart(),
      repr(multi.preamble), repr(multi.epilogue))
print([part.get_content() for part in multi.iter_parts()])
print(multi.get_body(("plain",)).get_content(),
      multi.get_body(("html",)).get_content())
print(multi.as_string())

alt = EmailMessage()
alt["Subject"] = "alt"
alt.set_content("plain text")
alt.add_alternative("<b>html</b>", subtype="html")
print([p.get_content_type() for p in alt.walk()])
print(alt.get_body(("plain",)).get_content().strip(),
      alt.get_body(("html",)).get_content().strip())

att = EmailMessage()
att["Subject"] = "att"
att.set_content("see attached")
att.add_attachment(b"\x00\x01binary",
                   maintype="application",
                   subtype="octet-stream", filename="a.bin")
parts = list(att.iter_attachments())
print(len(parts), parts[0].get_filename(),
      parts[0].get_content(), parts[0].is_attachment())
reparsed = BytesParser(policy=policy.default).parsebytes(
    att.as_bytes())
print([p.get_filename() for p in reparsed.iter_attachments()],
      list(reparsed.iter_attachments())[0].get_content())

b64 = Parser(policy=policy.default).parsestr(
    "Content-Type: text/plain; charset=utf-8\n"
    "Content-Transfer-Encoding: base64\n\naGVsbG8=\n")
print(repr(b64.get_content()))
qp = Parser().parsestr(
    "Content-Transfer-Encoding: quoted-printable\n\n"
    "caf=C3=A9=\ncontinued\n")
print(qp.get_payload(decode=True))

head = HeaderParser(policy=policy.default).parsestr(
    "Subject: only headers\nX-Tag: v\n\nbody ignored")
print(str(head["Subject"]), repr(head.get_payload()))

from_string = email.message_from_string(
    "Subject: via email\n\nbody\n", policy=policy.default)
print(str(from_string["Subject"]),
      repr(from_string.get_content()))
from_bytes = email.message_from_bytes(b"Subject: b\n\nx\n")
print(repr(from_bytes["Subject"]))

bad = Parser(policy=policy.default).parsestr(
    "Subject x\nFrom: a@x.com\n\nbody")
print([type(d).__name__ for d in bad.defects],
      repr(bad.get_payload()))
nob = Parser(policy=policy.default).parsestr(
    "Content-Type: multipart/mixed\n\nno boundary")
print([type(d).__name__ for d in nob.defects],
      nob.is_multipart())

unix = Parser(policy=policy.default).parsestr(
    "From a@x.com Tue Nov 14 22:13:20 2023\n"
    "Subject: s\n\nbody\n")
print(unix.get_unixfrom(), str(unix["Subject"]))
print(repr(unix.as_string(unixfrom=True)))

print(decode_header("=?utf-8?q?caf=C3=A9?= plain"))
print(str(make_header(decode_header(
    "=?utf-8?q?caf=C3=A9?= plain"))))
print(str(Header("café", charset="utf-8")))

mime = MIMEMultipart("mixed", boundary="FIXED")
mime["Subject"] = "mime"
mime.attach(MIMEText("hello mime"))
app = MIMEApplication(b"data", _subtype="octet-stream")
app.add_header("Content-Disposition", "attachment",
               filename="d.bin")
mime.attach(app)
print(mime.as_string())
print([p.get_content_type() for p in mime.walk()])

plain = Message()
plain["Subject"] = "compat"
plain.set_payload("payload text")
print(plain.as_string())
print(plain.get_content_type(), plain.is_multipart())
