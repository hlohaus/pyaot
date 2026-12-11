def factorial(n):
    result = 1
    for i in range(2, n + 1):
        result *= i
    return result

def is_even(n):
    if n == 0:
        return True
    return is_odd(n - 1)

def is_odd(n):
    if n == 0:
        return False
    return is_even(n - 1)

def greet(name, count):
    for i in range(count):
        print("hi", name)

counter = 0
def bump(amount):
    global counter
    counter += amount
    return counter

print(factorial(10))
print(is_even(10), is_odd(7))
greet("world", 2)
print(bump(5), bump(3), counter)
a, b = 1, 2
a, b = b, a
print(a, b)
