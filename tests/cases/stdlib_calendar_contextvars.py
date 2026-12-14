import calendar
import contextvars
import linecache
import os
import tempfile

print(calendar.isleap(2024), calendar.isleap(1900),
      calendar.leapdays(2000, 2020))
print(calendar.weekday(2026, 12, 14),
      calendar.monthrange(2026, 12))
print(calendar.monthcalendar(2026, 12))
print(calendar.month(2026, 12))
print(calendar.weekheader(2))
print(calendar.month_name[12], calendar.day_abbr[0])
print(calendar.timegm((1970, 1, 2, 0, 0, 0)))
cal = calendar.TextCalendar(firstweekday=6)
print(cal.formatmonth(2026, 12))
print(calendar.HTMLCalendar().formatmonth(2026, 12)[:80])

var = contextvars.ContextVar("var", default="dflt")
print(var.get())
token = var.set("one")
print(var.get())
ctx = contextvars.copy_context()


def change():
    var.set("two")
    return var.get()


print(ctx.run(change), var.get(), ctx.get(var))
var.reset(token)
print(var.get())
try:
    contextvars.ContextVar("missing").get()
except LookupError:
    print("LookupError")

fd, path = tempfile.mkstemp(suffix=".py")
os.write(fd, b"first\nsecond\nthird\n")
os.close(fd)
print(repr(linecache.getline(path, 2)))
print(linecache.getlines(path))
linecache.clearcache()
print(repr(linecache.getline(path, 99)))
os.remove(path)
