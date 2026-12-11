import io
import string
from abc import ABC, abstractmethod
from datetime import date, datetime, time, timedelta, timezone

d = date(2024, 2, 29)
print(d, d.weekday(), d.isoweekday(), d.isocalendar(), d.toordinal())
print(d + timedelta(days=1), d - timedelta(days=30))
print(date(2024, 3, 1) - date(2024, 2, 1))
dt = datetime(2024, 1, 15, 10, 30, 5, 123456)
print(dt, repr(dt), dt.isoformat(), dt.date(), dt.time())
print(dt + timedelta(hours=2), dt - timedelta(days=1))
print(datetime(2024, 1, 16) - dt)
aware = datetime(2024, 1, 15, 10, 0, tzinfo=timezone.utc)
print(aware.isoformat(), aware.timestamp())
print(datetime.fromtimestamp(1705314600, timezone.utc))
print(datetime.fromisoformat("2024-01-15T10:30:00+02:00"))
print(aware.astimezone(timezone(timedelta(hours=2))))
print(timedelta(days=1, hours=2, minutes=3),
      repr(timedelta(seconds=90)))
print(timedelta(hours=1).total_seconds(),
      timedelta(days=2) / timedelta(hours=12))
print(time(9, 5, 3), time(9, 5).isoformat(), repr(time(9, 5, 3, 10)))
print(dt.strftime("%Y-%m-%d %H:%M:%S"), d.strftime("%a %b %d %Y"))
print(date.fromisoformat("2024-12-31"),
      datetime.strptime("2024-01-15 10:30", "%Y-%m-%d %H:%M"))
print(timezone.utc, timezone(timedelta(hours=-5)).tzname(None))

s = io.StringIO("hello\nworld\n")
print(s.readline(), s.tell())
print(s.read())
s.seek(0)
print(s.readlines())
s.seek(5)
s.write("X")
print(s.getvalue())
print(list(io.StringIO("a\nb")))
b = io.BytesIO(b"abc\ndef")
print(b.readline(), b.read(), b.getvalue())
b.seek(0)
b.write(b"Z")
print(b.getvalue())

print(string.ascii_letters[:5], string.digits,
      string.capwords("hello world"))
t = string.Template("$who likes ${what} $$ $missing")
print(t.safe_substitute({"who": "kevin", "what": "tea"}))
print(t.substitute(who="a", what="b", missing="c"))


class Shape(ABC):
    @abstractmethod
    def area(self):
        pass


class Square(Shape):
    def area(self):
        return 9


print(Square().area())
try:
    Shape()
except TypeError as e:
    print("TypeError:", e)
