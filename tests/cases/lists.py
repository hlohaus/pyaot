nums = [5, 3, 8, 1]
print(nums, len(nums), nums[0], nums[-1])
nums.append(9)
nums[1] = 30
nums[0] += 100
print(nums)
total = 0
for n in nums:
    total += n
print("sum", total)
print(8 in nums, 7 in nums)
more = nums + [2, 4]
print(more)
empty = []
print(empty, len(empty))
def double_all(values):
    out = []
    for v in values:
        out.append(v * 2)
    return out
print(double_all([1, 2, 3]))
# bubble sort
data = [9, 4, 7, 1, 8, 2]
for i in range(len(data)):
    for j in range(len(data) - 1):
        if data[j] > data[j + 1]:
            tmp = data[j]
            data[j] = data[j + 1]
            data[j + 1] = tmp
print(data)
