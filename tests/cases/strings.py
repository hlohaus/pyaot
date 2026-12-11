s = "hello"
print(s, len(s), s[1], s[-1])
print(s + " " + "world", "ab" * 3)
print(s == "hello", s != "bye", s < "world")
print("ell" in s, "z" not in s)
name = "Ada"
score = 98.456
print(f"{name} scored {score:.1f} ({score:.0%})")
print(str(42), str(1.5), str(True))
for ch in "abc":
    print(ch, end=".")
print()
print("a", "b", sep="|", end=";\n")
print()
