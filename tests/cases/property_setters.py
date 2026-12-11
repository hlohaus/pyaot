class Temp:
    def __init__(self, c: float):
        self._c = c
    @property
    def celsius(self) -> float:
        return self._c
    @celsius.setter
    def celsius(self, value: float):
        if value < -273.15:
            raise ValueError("too cold")
        self._c = value
    @celsius.deleter
    def celsius(self):
        self._c = 0.0
    @property
    def fahrenheit(self) -> float:
        return self._c * 9.0 / 5.0 + 32.0
    @fahrenheit.setter
    def fahrenheit(self, value: float):
        self._c = (value - 32.0) * 5.0 / 9.0

t = Temp(100.0)
print(t.celsius, t.fahrenheit)
t.celsius = 0.0
print(t.fahrenheit)
t.fahrenheit = 212.0
print(t.celsius)
try:
    t.celsius = -300.0
except ValueError:
    print("caught")
del t.celsius
print(t.celsius)
t.celsius += 10.0
print(t.celsius)
