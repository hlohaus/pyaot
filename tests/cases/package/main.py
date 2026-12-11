import mypkg.core as core
from mypkg import greet, VERSION
from mypkg.sub import util

print(greet("kevin"), VERSION)
print(core.greet("world"))
print(util.shout("hey"))
