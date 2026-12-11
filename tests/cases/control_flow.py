total = 0
for i in range(10):
    if i == 3:
        continue
    if i == 8:
        break
    total += i
print(total)
n = 0
while n < 5:
    print(n, end=" ")
    n += 1
print()
for i in range(10, 0, -3):
    print(i, end=",")
print()
x = 7
print("big" if x > 5 else "small")
print(1 < x < 10, x == 7 and x != 8, not False, True or False)
for i in range(3):
    pass
else:
    print("for-else ran")
while False:
    print("never")
else:
    print("while-else ran")
