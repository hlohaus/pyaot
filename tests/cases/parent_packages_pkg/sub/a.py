class A:
    url = "a"
    @classmethod
    def hi(cls) -> str:
        return "hi " + cls.url
