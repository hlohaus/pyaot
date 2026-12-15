import asyncio


class Api:
    def __init__(self):
        self.conversations = {}
        self.handler = None

    def register(self):
        prefix = "/v1"

        async def handler(stream=True):
            config_provider = "P"
            first = "Hello"

            async def streaming():
                yield f"data: {first} {prefix}\n\n"
                if config_provider not in self.conversations:
                    self.conversations[config_provider] = {}
                yield "data: [DONE]\n\n"

            return streaming()

        self.handler = handler


async def main():
    api = Api()
    api.register()
    gen = await api.handler()
    async for chunk in gen:
        print(repr(chunk))
    print(api.conversations)


asyncio.run(main())
