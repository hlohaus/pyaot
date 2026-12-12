from typing import Type


class First:
    name = "first"


class Second:
    name = "second"


def class_name(cls: type[First]):
    return cls.name


def legacy_class_name(cls: Type[First]):
    return cls.name


print(class_name(First), class_name(Second))
print(legacy_class_name(First), legacy_class_name(Second))
