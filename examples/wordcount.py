words = ["the", "quick", "brown", "fox", "the", "lazy", "dog", "the"]
counts = {}
for word in words:
    counts[word] = counts.get(word, 0) + 1
print(counts)
print("the:", counts["the"])
print("missing:", counts.get("cat", 0))
print("distinct:", len(counts))
for word, n in counts.items():
    print(word, n)
if "fox" in counts:
    print("fox is present")
