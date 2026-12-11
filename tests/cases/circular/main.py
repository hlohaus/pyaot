import a
import b
from a import value as a_value
from b import get_a_value

print(a.value, b.value)
print(a.get_b_value(), b.get_a_value(), a.get_b_name())
print(a_value, get_a_value())
