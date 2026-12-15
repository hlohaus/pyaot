class Conv:
    def get_dict(self):
        return {"x": 1}


def filter_none(**kwargs):
    return {k: v for k, v in kwargs.items() if v is not None}


class Template:
    max_tokens = None
    add_user = True

    @classmethod
    async def create(cls, model: str, temperature: float = None,
                     max_tokens: int = None, top_p: float = None,
                     stop=None, stream: bool = None, user: str = None,
                     conversation: Conv = None, **kwargs):
        print("args", temperature, max_tokens, top_p, stop, stream, user, conversation)
        print("cls", cls.max_tokens, cls.add_user)
        data = filter_none(
            messages=[{"role": "user", "content": "hi"}],
            model=model,
            temperature=temperature,
            max_tokens=max_tokens if max_tokens is not None else cls.max_tokens,
            top_p=top_p,
            stop=stop,
            stream=stream,
            user=user if cls.add_user else None,
            conversation=conversation.get_dict() if conversation else None,
        )
        print("data", data)
        yield data


import asyncio


async def main():
    Custom = type("127001:18099", (Template,), {"base_url": "http://x/v1"})
    async for chunk in Custom.create("mock-model", stream=False):
        print(chunk)


asyncio.run(main())
