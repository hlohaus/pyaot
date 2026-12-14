from typing import TypedDict


class Message(TypedDict, total=False):
    role: str
    content: str


try:
    from typing_extensions import TypedDict as ExtTypedDict
except ImportError:
    from typing import TypedDict as ExtTypedDict


class Part(ExtTypedDict, total=False):
    type: str
    text: str


message = Message(role="user", content="hello")
print(message["role"], message.get("content"), len(message))
message["content"] = "hi"
print(sorted(message.keys()), message == {"role": "user",
                                           "content": "hi"})
part = Part(type="text", text="x")
print(part["type"], part["text"], len(part))
