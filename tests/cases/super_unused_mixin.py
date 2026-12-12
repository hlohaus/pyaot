import asyncio


class AuthMixin:
    @classmethod
    async def create(cls, model, **kwargs):
        if kwargs.get("api_key") is None:
            async for chunk in super().create(model, **kwargs):
                yield chunk
            return
        yield f"authed:{model}"


async def main():
    async for chunk in AuthMixin.create("m", api_key="k"):
        print(chunk)
    try:
        async for chunk in AuthMixin.create("m"):
            print(chunk)
    except AttributeError:
        print("AttributeError")

asyncio.run(main())
