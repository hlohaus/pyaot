import a

value = 2
name = "bee"

def get_a_value():
    # Deferred use: a.value exists by call time.
    return a.value

print("b initialized (a partially initialized)")
