# Packages with no shim (headroom, gpt4all, langchain_community,
# pydantic_ai) raise ModuleNotFoundError standalone, so the program's
# ImportError / ModuleNotFoundError fallbacks run.
try:
    from headroom import compress
except ImportError as e:
    compress = None
    print("headroom:", type(e).__name__)
try:
    from gpt4all import GPT4All
except ImportError as e:
    print("gpt4all:", type(e).__name__)
try:
    from pydantic_ai.models import Model
except ModuleNotFoundError as e:
    print("pydantic_ai:", type(e).__name__)
try:
    import langchain_community.chat_models
except ImportError as e:
    print("langchain_community:", type(e).__name__)
print(compress is None)
