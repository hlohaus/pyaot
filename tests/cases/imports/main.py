import helper
from helper import add, VALUE, Box

print("main start")
print(VALUE, helper.VALUE, add(VALUE, 2))
helper.state = "changed"
print(helper.state)
box = Box("gift")
print(box, helper.Box("other"))
