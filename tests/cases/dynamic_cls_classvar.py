import asyncio


class Base:
    base_url = ""

    @classmethod
    def create_sync(cls):
        print("sync", cls.base_url)
        return cls.base_url

    @classmethod
    async def create_async(cls):
        print("async", cls.base_url)
        return cls.base_url

    @classmethod
    async def create_gen(cls):
        print("gen", cls.base_url)
        yield cls.base_url


async def main():
    Custom = type("127001:18099", (Base,),
                  {"base_url": "http://127.0.0.1:18099/v1"})
    print(Custom.create_sync())
    print(await Custom.create_async())
    async for chunk in Custom.create_gen():
        print("chunk", chunk)


asyncio.run(main())
