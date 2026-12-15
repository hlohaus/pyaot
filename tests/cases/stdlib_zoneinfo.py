from zoneinfo import ZoneInfo, ZoneInfoNotFoundError, TZPATH
from zoneinfo import available_timezones, reset_tzpath
from datetime import datetime, timezone, timedelta

berlin = ZoneInfo("Europe/Berlin")
print(berlin, repr(berlin), berlin.key)
print(berlin == ZoneInfo("Europe/Berlin"))
print(hash(berlin) == hash(ZoneInfo("Europe/Berlin")))
print(TZPATH[0])

for ts in (0, 1700000000, 1719792000, 1735689600):
    d = datetime.fromtimestamp(ts, berlin)
    print(ts, d, d.tzname(), d.utcoffset(), d.dst(), d.fold)

for key in ("America/New_York", "Asia/Kathmandu",
            "Australia/Lord_Howe", "Europe/Dublin", "UTC"):
    z = ZoneInfo(key)
    d = datetime.fromtimestamp(1719792000, z)
    print(key, d, d.tzname(), d.dst())

# fold (fall-back, ambiguous) and gap (spring-forward)
for fold in (0, 1):
    d = datetime(2024, 10, 27, 2, 30, tzinfo=berlin, fold=fold)
    print("fold", fold, d.utcoffset(), d.tzname(), d.dst(),
          int(d.timestamp()))
    d = datetime(2024, 3, 31, 2, 30, tzinfo=berlin, fold=fold)
    print("gap", fold, d.utcoffset(), d.tzname(), d.dst(),
          int(d.timestamp()))

# astimezone both ways, incl. across a transition
utc_dt = datetime(2024, 6, 30, 22, 30, tzinfo=timezone.utc)
print(utc_dt.astimezone(berlin))
print(datetime(2024, 7, 1, 0, 30, tzinfo=berlin)
      .astimezone(timezone.utc))
print(datetime(2024, 1, 15, 12, tzinfo=berlin)
      .astimezone(ZoneInfo("America/New_York")))

# fromutc contract
try:
    berlin.fromutc(datetime(2024, 1, 1, tzinfo=timezone.utc))
except ValueError as e:
    print("ValueError", e)
print(berlin.fromutc(
    datetime(2024, 10, 27, 1, 30, tzinfo=berlin)))

# utcoffset/dst/tzname of None
print(berlin.utcoffset(None), berlin.dst(None),
      berlin.tzname(None))

# historical and footer-rule (post-transition-table) times
for y, m in ((1900, 7), (1945, 7), (2040, 1), (2040, 7),
             (2050, 7)):
    d = datetime(y, m, 15, 12, tzinfo=berlin)
    print(y, m, d.utcoffset(), d.tzname(), d.dst())

# arithmetic keeps wall time, offset follows the rules
d = datetime(2024, 3, 30, 12, tzinfo=berlin) + timedelta(days=2)
print(d, d.utcoffset())

# from_file
with open("/usr/share/zoneinfo/Europe/Berlin", "rb") as f:
    z2 = ZoneInfo.from_file(f, key="Custom/Berlin")
print(repr(z2), z2.key)
print(datetime(2024, 7, 1, 12, tzinfo=z2).utcoffset())

# errors
for bad in ("No/Such_Zone", "../etc/passwd", "/etc/passwd"):
    try:
        ZoneInfo(bad)
    except ZoneInfoNotFoundError as e:
        print("ZoneInfoNotFoundError", e.args[0])
    except ValueError as e:
        print("ValueError", e)

zones = available_timezones()
print("Europe/Berlin" in zones, "UTC" in zones, len(zones) > 400)
reset_tzpath()
print(TZPATH)
ZoneInfo.clear_cache()
print(ZoneInfo("Europe/Berlin").key)
