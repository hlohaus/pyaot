def resolve_media(kwargs: dict, image=None, image_name: str = None) -> None:
    print("resolve", kwargs)
    if image is not None:
        kwargs["media"] = [(image, image_name)]
    for idx, media in enumerate(kwargs.get("media", [])):
        print(idx, media)


def create(**kwargs):
    print("create", kwargs)
    resolve_media(kwargs, None, None)
    print(kwargs)


create(timeout=600, ignored=[])
