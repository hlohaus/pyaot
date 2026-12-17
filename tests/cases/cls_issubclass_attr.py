from typing import Any


class AsyncGen:
    @classmethod
    async def create_async_generator(cls, model, messages):
        yield "x"


class Abstract:
    @classmethod
    def get_parameters(cls):
        print(issubclass(cls, AsyncGen))
        fn = (
            cls.create_async_generator
            if issubclass(cls, AsyncGen)
            else cls.create_completion
        )
        print(fn is not None)
        return {}


class Duck(AsyncGen, Abstract):
    pass


print(Duck.get_parameters())


def load() -> Any:
    return Duck


print(load().get_parameters())
