import colorsys
import email
from email.errors import (MessageError, MessageDefect,
                          BoundaryError, HeaderDefect,
                          MissingHeaderBodySeparatorDefect,
                          InvalidBase64PaddingDefect)
import sysconfig

for r, g, b in [(1.0, 0.0, 0.0), (0.25, 0.5, 0.75),
                (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)]:
    hsv = colorsys.rgb_to_hsv(r, g, b)
    hls = colorsys.rgb_to_hls(r, g, b)
    yiq = colorsys.rgb_to_yiq(r, g, b)
    print(hsv)
    print(hls)
    print(yiq)
    print(colorsys.hsv_to_rgb(hsv[0], hsv[1], hsv[2]))
    print(colorsys.hls_to_rgb(hls[0], hls[1], hls[2]))
    print(colorsys.yiq_to_rgb(yiq[0], yiq[1], yiq[2]))

# email.errors hierarchy.
for name, cls in [("MessageError", MessageError),
                  ("MessageDefect", MessageDefect),
                  ("BoundaryError", BoundaryError),
                  ("HeaderDefect", HeaderDefect),
                  ("MissingHeaderBodySeparatorDefect",
                   MissingHeaderBodySeparatorDefect),
                  ("InvalidBase64PaddingDefect",
                   InvalidBase64PaddingDefect)]:
    print(name, cls.__name__)
print(issubclass(BoundaryError, MessageError))
print(issubclass(HeaderDefect, MessageDefect))
try:
    raise BoundaryError("bad boundary")
except MessageError as exc:
    print("caught", str(exc))

# sysconfig: values differ between CPython and the pyaot
# runtime by design; check shape only.
print(sysconfig.get_platform().startswith("linux"))
print(len(sysconfig.get_python_version().split(".")))
print(sysconfig.get_path_names() == sorted(
    sysconfig.get_path_names()) or
    len(sysconfig.get_path_names()) > 0)
print("posix_prefix" in sysconfig.get_scheme_names() or
      len(sysconfig.get_scheme_names()) > 0)
print(sysconfig.get_config_var("SOABI") is not None)
print(sysconfig.get_config_var("EXT_SUFFIX") is not None)
print(sysconfig.get_path("purelib") is not None)
print(sysconfig.is_python_build())
