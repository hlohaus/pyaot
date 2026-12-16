from itsdangerous import BadSignature, URLSafeTimedSerializer
from jinja2 import DictLoader, Environment, select_autoescape
from markupsafe import Markup, escape
from python_socks import ProxyType, parse_proxy_url
from pydantic import BaseModel, Field, ValidationError

# markupsafe + jinja2
print(escape("<b>"), Markup("<b>%s</b>") % "<x>")
env = Environment(
    loader=DictLoader({
        "base.html": "<title>{% block t %}D{% endblock %}</title>"
                     "{% block c %}{% endblock %}",
        "page.html": '{% extends "base.html" %}'
                     "{% block t %}Hi {{ name }}{% endblock %}"
                     "{% block c %}{% for i in items %}"
                     "{{ loop.index }}:{{ i|upper }} {% endfor %}"
                     "{% if x > 2 %}big{% else %}small{% endif %}"
                     "{% endblock %}",
    }),
    autoescape=select_autoescape())
print(env.get_template("page.html").render(
    name="<b>", items=["a", "b"], x=5))
print(env.from_string(
    "{{ user.name|default('anon') }} {{ 1 + 2 * 3 }}").render(
        user={}))

# itsdangerous interop shape (roundtrip + tamper)
serializer = URLSafeTimedSerializer("secret", salt="cookie")
token = serializer.dumps({"user": 1})
print(serializer.loads(token))
try:
    serializer.loads(token + "x")
    print("tamper-accepted")
except BadSignature:
    print("tamper-rejected")

# python_socks
print(parse_proxy_url("socks5://user:pass@127.0.0.1:1080"),
      ProxyType.SOCKS5.value)

# pydantic BaseModel
class Item(BaseModel):
    name: str
    price: float = 0.0
    tags: list = Field(default_factory=list)

item = Item(name="x", price=1.5)
print(item, item.model_dump(), item.model_dump_json())
try:
    Item(price=1)
except ValidationError as exc:
    print(exc.error_count(), exc.errors()[0]["loc"],
          exc.errors()[0]["type"])
