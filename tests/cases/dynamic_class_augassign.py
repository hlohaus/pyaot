class Base:
    live = 0


Custom = type("127001:18099", (Base,), {"base_url": "http://x/v1"})


def bump(provider):
    print("live", provider.live)
    provider.live += 1
    print("live2", provider.live)


bump(Custom)
print(Custom.live, Base.live)
