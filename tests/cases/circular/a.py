# Circular import: b imports a while a is partially initialized.
import b

value = 1

def get_b_value():
    return b.value

def get_b_name():
    return b.name

print("a initialized, b.value =", b.value)
