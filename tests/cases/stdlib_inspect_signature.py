from inspect import signature


class P:
    @classmethod
    def get_models(cls, api_key=None, base_url=None):
        return []

    @staticmethod
    def other(ignored=None):
        return []

    def inst(self, x, y=2, *args, z=3, **kw):
        return x


print(list(signature(P.get_models).parameters))
print(list(signature(P.other).parameters))
print(list(signature(P().inst).parameters))
print(signature(P().inst))
