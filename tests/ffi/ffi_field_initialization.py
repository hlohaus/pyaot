from decimal import Decimal


class Text:
    def __init__(self):
        self.value = "text"
        self.items = ["one"]


class Foreign:
    def __init__(self):
        self.value = Decimal("1.5")
        self.items = Decimal("2.5")


text = Text()
foreign = Foreign()
print(text.value, text.items)
print(foreign.value, foreign.items)
