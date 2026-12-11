def safe_div(a: int, b: int) -> int:
    try:
        return a // b
    except ZeroDivisionError:
        return -1

print(safe_div(10, 2), safe_div(1, 0))
d = {"a": 1}
try:
    print(d["missing"])
except KeyError as e:
    print("caught", e)
try:
    raise ValueError("bad input")
except (TypeError, ValueError) as e:
    print("caught", e)
finally:
    print("finally ran")
try:
    x = [1, 2][5]
except IndexError:
    print("index error")
else:
    print("no error")
try:
    assert 1 == 2, "math broke"
except AssertionError as e:
    print("assert caught:", e)
for i in range(5):
    try:
        if i == 2:
            continue
        if i == 4:
            break
        print(i, end=" ")
    except Exception:
        print("never")
print()
try:
    try:
        raise RuntimeError("inner")
    except ValueError:
        print("wrong")
except RuntimeError as e:
    print("outer caught", e)
