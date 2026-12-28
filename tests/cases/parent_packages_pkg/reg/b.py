class B:
    url = "b"
    @classmethod
    def hi(cls) -> str:
        return "hi " + cls.url
