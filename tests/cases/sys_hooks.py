import sys
print(sys.getprofile(), sys.gettrace())
def hook(frame, event, arg):
    pass
sys.setprofile(hook)
print(sys.getprofile() is hook)
sys.setprofile(None)
print(sys.getprofile())
print(sys.getswitchinterval())
sys.setswitchinterval(0.01)
print(sys.getswitchinterval(), sys.getdefaultencoding(), sys.intern("abc"), sys.is_finalizing())
