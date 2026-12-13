import os
import subprocess

result = subprocess.run(
    ["python3", "-c",
     "import sys; print('hi'); print('err', file=sys.stderr)"],
    capture_output=True, text=True)
print(result.returncode, repr(result.stdout), repr(result.stderr))
print(subprocess.check_output(["echo", "hello"],
                              text=True).strip())
print(subprocess.call(["true"]), subprocess.call(["false"]))
print(subprocess.check_call(["true"]))
result = subprocess.run(["cat"], input="abc\n",
                        capture_output=True, text=True)
print(repr(result.stdout))
result = subprocess.run(["cat"], input=b"bytes\n",
                        capture_output=True)
print(repr(result.stdout))
proc = subprocess.Popen(["echo", "pipe"],
                        stdout=subprocess.PIPE, text=True)
print(proc.communicate(), proc.returncode, proc.poll())
proc = subprocess.Popen(
    ["python3", "-c",
     "import sys; sys.stdout.write(sys.stdin.read().upper())"],
    stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
out, _err = proc.communicate("shout\n")
print(repr(out), proc.returncode)
proc = subprocess.Popen(["echo", "devnull"],
                        stdout=subprocess.DEVNULL)
print(proc.wait())
proc = subprocess.Popen(
    ["python3", "-c",
     "import sys; print('o'); print('e', file=sys.stderr)"],
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
print(repr(proc.communicate()[0]))
try:
    subprocess.run(["sleep", "5"], timeout=0.2)
except subprocess.TimeoutExpired as exc:
    print("timeout", round(float(exc.timeout), 1))
try:
    subprocess.run(["definitely-not-a-program-xyz"])
except FileNotFoundError:
    print("fnf")
try:
    subprocess.check_output(["false"])
except subprocess.CalledProcessError as exc:
    print("cpe", exc.returncode, str(exc))
print(subprocess.run("echo shell", shell=True,
                     capture_output=True, text=True).stdout.strip())
env = {"X": "42", "PATH": os.environ["PATH"]}
result = subprocess.run(
    ["python3", "-c",
     "import os; print(os.environ['X'], os.getcwd())"],
    capture_output=True, text=True, env=env, cwd="/tmp")
print(result.stdout.strip())
proc = subprocess.Popen(["sleep", "5"])
proc.terminate()
print(proc.wait() < 0)
print(subprocess.getoutput("echo gout"))
print(subprocess.getstatusoutput("echo gso; exit 3"))
