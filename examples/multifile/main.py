import helper
import helper as h
from helper import square, GREETING

print(GREETING)
print(helper.GREETING)
print(square(9), h.square(3))
print(helper.bump(), helper.bump(), helper.counter)
p = helper.Point(3, 4)
print(p, p.length2())
