import difflib

m = difflib.SequenceMatcher(None, "private Thread currentThread;",
                            "private volatile Thread currentThread;")
print(m.ratio())
print(m.get_matching_blocks())
print(m.get_opcodes())
print(m.find_longest_match())
print(difflib.SequenceMatcher(None, "abcd", "bcde").ratio())
print(difflib.SequenceMatcher(
    difflib.IS_CHARACTER_JUNK, "private Thread currentThread;",
    "private volatile Thread currentThread;").ratio())
print(difflib.get_close_matches("appel",
                                ["apple", "ape", "peach", "puppy"]))
print(difflib.get_close_matches("wheel", ["while", "wheels", "hello"]))
a = ["one\n", "two\n", "three\n", "four\n", "five\n"]
b = ["one\n", "two\n", "3\n", "four\n", "five\n", "six\n"]
for line in difflib.unified_diff(a, b, "a.txt", "b.txt"):
    print(line, end="")
for line in difflib.context_diff(a, b, "a.txt", "b.txt"):
    print(line, end="")
delta = list(difflib.ndiff(a, b))
for line in delta:
    print(line, end="")
print(list(difflib.restore(delta, 1)))
print(list(difflib.restore(delta, 2)))
print(list(difflib.Differ().compare(a, b)) == delta)
s = difflib.SequenceMatcher(None, "qabxcd", "abycdf")
print(s.quick_ratio(), s.real_quick_ratio())
print(list(s.get_grouped_opcodes()))
big_a = "x" * 300 + "abc"
big_b = "x" * 300 + "abd"
print(difflib.SequenceMatcher(None, big_a, big_b).get_opcodes())
print(difflib.IS_LINE_JUNK("\n"), difflib.IS_LINE_JUNK("x\n"),
      difflib.IS_CHARACTER_JUNK(" "), difflib.IS_CHARACTER_JUNK("x"))
