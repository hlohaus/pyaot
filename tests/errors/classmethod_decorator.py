class Box:
    @classmethod
    def make(cls, v: int) -> int:
        return v * 2

print(Box.make(3))
