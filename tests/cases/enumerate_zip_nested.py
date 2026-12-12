fingerprints = ["a^1", "b^2", "c^3"]
values = ["ua1", "ua2", "ua3"]
for i, (fp, bx_ua) in enumerate(zip(fingerprints, values)):
    print(f"{i + 1}. {fp.split('^')[0]} {bx_ua}")
for i, (fp, n) in enumerate(zip(fingerprints, [1, 2, 3]), 10):
    print(i, fp, n * 2)
