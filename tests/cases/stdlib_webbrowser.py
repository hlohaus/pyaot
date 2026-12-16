import os

# Point $BROWSER at a harmless real command; open() must launch
# it in the background and report success.  The command writes
# the URL to a file so the launch is observable.
marker = os.path.join(os.getcwd(), "browser-marker.txt")
script = os.path.join(os.getcwd(), "fake-browser.sh")
if os.path.exists(marker):
    os.remove(marker)
with open(script, "w") as handle:
    # Atomic rename: open() and open_new() both launch this in
    # the background, and a plain `> marker` truncation races
    # with the read below (empty marker under load).
    handle.write("#!/bin/sh\nprintf '%s' \"$1\" > " + marker +
                 ".tmp.$$ && mv " + marker + ".tmp.$$ " +
                 marker + "\n")
os.chmod(script, 0o755)
os.environ["BROWSER"] = script

import webbrowser

print(webbrowser.open("https://example.com/page"))
print(webbrowser.open_new("https://example.com/page"))
controller = webbrowser.get()
print(controller is not None)
try:
    webbrowser.get("no-such-browser-xyz")
except webbrowser.Error as exc:
    print("Error", exc)

# Give the background opener a moment, then check the marker.
import time
for _ in range(50):
    if os.path.exists(marker) and os.path.getsize(marker) > 0:
        break
    time.sleep(0.1)
with open(marker) as handle:
    print(handle.read())
