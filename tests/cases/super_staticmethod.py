import asyncio


class Api:
    @staticmethod
    async def get_provider_models(provider: str, api_key=None,
                                  base_url=None, ignored=None):
        return [provider, api_key, base_url, ignored]


class Backend(Api):
    def get_provider_models(self, provider: str):
        return super().get_provider_models(provider, "k", None, ["x"])


print(asyncio.run(Backend().get_provider_models("Airforce")))
