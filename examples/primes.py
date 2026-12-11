# Sieve of Eratosthenes with a list[int]
def sieve(limit):
    is_prime = []
    for i in range(limit + 1):
        is_prime.append(1)
    is_prime[0] = 0
    is_prime[1] = 0
    p = 2
    while p * p <= limit:
        if is_prime[p]:
            multiple = p * p
            while multiple <= limit:
                is_prime[multiple] = 0
                multiple += p
        p += 1
    primes = []
    for i in range(limit + 1):
        if is_prime[i]:
            primes.append(i)
    return primes

result = sieve(100)
print("primes up to 100:", len(result))
print(result)
