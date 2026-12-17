class Api:
    def _format(self, t, content=None):
        return {"type": t, t: content}

    def stream(self):
        yield self._format("provider", {"name": "x"})
        yield self._format("message", "hi")


class Backend(Api):
    def _format(self, t, content=None) -> str:
        return f"event: {t}\ndata: {content}\n\n"


for chunk in Backend().stream():
    print(type(chunk).__name__, chunk)
for chunk in Api().stream():
    print(type(chunk).__name__, chunk)
