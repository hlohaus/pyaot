class Animal:
    kingdom = "Animalia"

    def __init__(self, name, legs):
        self.name = name
        self.legs = legs

    def describe(self):
        return self.name + " has " + str(self.legs) + " legs"

    def __str__(self):
        return "Animal(" + self.name + ")"


class Dog(Animal):
    def __init__(self, name):
        super().__init__(name, 4)
        self.good = True

    def describe(self):
        return super().describe() + " and is a good dog"

    def __str__(self):
        return "Dog(" + self.name + ")"


rex = Dog("Rex")
spider = Animal("Charlotte", 8)
print(rex)
print(spider)
print(rex.describe())
print(spider.describe())
print(Animal.kingdom, rex.kingdom)
print(isinstance(rex, Animal), isinstance(spider, Dog))
def show(animal):
    print(animal, "-", animal.describe())


show(rex)
show(spider)
