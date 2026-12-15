from typing import Optional
from pydantic import BaseModel


class Config(BaseModel):
    timeout: Optional[int] = None
    stream_timeout: Optional[int] = None
    model: str = ""


def fix(config: Config):
    if config.timeout is None:
        config.timeout = 30
    print("fix", config.timeout, config.stream_timeout)


c = Config(model="m")
print(c.timeout, c.stream_timeout, c.model_dump(exclude_none=True))
fix(c)
print(c.timeout, c.model_dump(exclude_none=True))
