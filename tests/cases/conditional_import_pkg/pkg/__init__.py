try:
    from nonexistent_pkg_xyz import Thing
    from .a import Widget
    has = True
except ImportError:
    from .b import Widget
    has = False
