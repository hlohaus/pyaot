# Parent package init: pyaot initializes parents that are part of
# the compiled graph (from a.b.c import x runs a, then a.b, then
# a.b.c when they were discovered); a parent that is only reached
# as an intermediate package is not compiled (documented subset).
