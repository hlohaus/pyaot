nums = [5, 2, 8, 1, 9, 3]
print([n * n for n in nums if n % 2 == 1])
print({str(n): n * n for n in range(4)})
print({n % 3 for n in nums} == {0, 1, 2})
print([x + y for x in [1, 2] for y in [10, 20]])
print(sum(nums), sum(n for n in nums if n > 3), any(n > 8 for n in nums), all(n > 0 for n in nums))
print(min(nums), max(nums), min(n * 2 for n in nums))
print(sorted(nums), sorted(nums, reverse=True))
words = ["pear", "fig", "apple", "kiwi"]
print(sorted(words), sorted(words, key=len))
print(sorted(words, key=lambda w: w[0]))
rev_s = reversed("abc")
print([n for n in reversed([1, 2, 3])])
for ch in rev_s:
    print(ch, end="")
print()
for i, w in enumerate(words, 1):
    print(i, w)
for a, b in zip([1, 2, 3], "xyz"):
    print(a, b)
double = lambda x: x * 2
print(double(21), list(map(double, [1, 2, 3])), list(filter(lambda n: n % 2 == 0, nums)))
print(chr(65), ord("A"), hex(255), oct(8), bin(5))
pairs = [(1, "a"), (2, "b")]
print([p[1] for p in pairs])
for num, letter in pairs:
    print(num, letter)
