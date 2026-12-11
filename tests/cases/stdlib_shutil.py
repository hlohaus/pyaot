import os, shutil
shutil.rmtree("/tmp/shutil_src", ignore_errors=True)
shutil.rmtree("/tmp/shutil_dst", ignore_errors=True)
os.makedirs("/tmp/shutil_src/sub", exist_ok=True)
with open("/tmp/shutil_src/a.txt", "w") as f:
    f.write("hello")
with open("/tmp/shutil_src/sub/b.txt", "w") as f:
    f.write("world!")
print(shutil.copy("/tmp/shutil_src/a.txt", "/tmp/shutil_copy.txt"))
print(open("/tmp/shutil_copy.txt").read())
shutil.copytree("/tmp/shutil_src", "/tmp/shutil_dst")
print(sorted(os.listdir("/tmp/shutil_dst")), open("/tmp/shutil_dst/sub/b.txt").read())
print(shutil.which("python3") != "", bool(shutil.which("no-such-cmd-xyz")))
print(shutil.move("/tmp/shutil_copy.txt", "/tmp/shutil_moved.txt"))
shutil.rmtree("/tmp/shutil_dst")
shutil.rmtree("/tmp/shutil_src")
os.remove("/tmp/shutil_moved.txt")
print("done")
