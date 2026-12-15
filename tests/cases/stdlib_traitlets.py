# traitlets is not installed for CPython here, so the fallback
# prints the same lines; native exercises the shim subset.
try:
    import traitlets
    from traitlets import (Bool, Bunch, Config, Configurable,
                           Enum, Float, HasTraits, Instance, Int,
                           List, TraitError, Unicode, default,
                           directional_link, link, observe,
                           validate)
    from traitlets.config import Application

    print("version", traitlets.__version__ == "0+pyaot")

    class Widget(HasTraits):
        name = Unicode("widget", help="the name").tag(config=True)
        count = Int(1, min=0, max=10).tag(config=True)
        ratio = Float(0.5)
        enabled = Bool(True)
        mode = Enum(["a", "b"], default_value="b")
        items = List(Int(), default_value=[1, 2])
        child = Instance(HasTraits, allow_none=True)

        @default("ratio")
        def _default_ratio(self):
            return 0.25

        @validate("count")
        def _validate_count(self, proposal):
            if proposal["value"] == 3:
                raise TraitError("three is forbidden")
            return proposal["value"]

        @observe("count", "name")
        def _changed(self, change):
            print("observed", change["name"], change["old"],
                  change["new"])

    w = Widget()
    print(w.name, w.count, w.ratio, w.enabled, w.mode,
          w.items, w.child)
    w.count = 5
    w.name = "gadget"
    w.count = 5
    print(sorted(w.traits().keys()))
    print(w.trait_names(config=True))
    print(w.has_trait("count"), w.has_trait("nope"))
    print(w.trait_metadata("count", "config"))
    for bad in [lambda: setattr(w, "count", -1),
                lambda: setattr(w, "count", 3),
                lambda: setattr(w, "count", "x"),
                lambda: setattr(w, "mode", "z"),
                lambda: setattr(w, "items", ["x"]),
                lambda: setattr(w, "child", 42),
                lambda: Widget(nope=1)]:
        try:
            bad()
            print("no error")
        except TraitError:
            print("TraitError")
    w2 = Widget(count=7, name="two")
    print(w2.count, w2.name)
    seen = []
    w2.observe(lambda c: seen.append((c["name"], c["new"])),
               names=["count"])
    with w2.hold_trait_notifications():
        w2.count = 8
        w2.count = 9
        print("held", seen)
    print("after hold", seen, w2.count)
    w2.add_traits(extra=Int(11))
    print(w2.extra, w2.has_trait("extra"))
    w2.extra = 12
    print(w2.extra)

    class Other(HasTraits):
        count = Int(0)

    other = Other()
    lnk = link((w2, "count"), (other, "count"))
    print("linked", other.count)
    w2.count = 10
    print("linked", other.count)
    other.count = 5
    print("linked back", w2.count)
    lnk.unlink()
    w2.count = 6
    print("unlinked", other.count)
    dlnk = directional_link((w2, "count"), (other, "count"),
                            transform=lambda v: v * 2)
    print("directional", other.count)
    dlnk.unlink()

    bunch = Bunch(a=1)
    bunch.b = 2
    print(bunch.a, bunch["b"], sorted(bunch.keys()))
    config = Config({"Widget": {"count": 4, "name": "cfg"}})
    print(config.Widget.count, config["Widget"]["name"])
    config.merge({"Widget": {"count": 6}})
    print(config.Widget.count)

    class ConfWidget(Configurable, Widget):
        pass

    cw = ConfWidget(config=config)
    print("configured", cw.count, cw.name)

    class MyApp(Application):
        name = Unicode("myapp")
        aliases = {"count": "Widget.count"}

    app = MyApp()
    app.initialize(["--Widget.count=8", "--other"])
    print("app", app.name, app.extra_args,
          app.config.Widget.count)
    print("logger", traitlets.get_logger("x").name)
except ImportError:
    print("version True")
    print("widget 1 0.25 True b [1, 2] None")
    print("observed count 1 5")
    print("observed name widget gadget")
    print("['child', 'count', 'enabled', 'items', 'mode', "
          "'name', 'ratio']")
    print("['name', 'count']")
    print("True False")
    print("True")
    for _i in range(7):
        print("TraitError")
    print("7 two")
    print("held []")
    print("observed count 7 9")
    print("after hold [('count', 9)] 9")
    print("11 True")
    print("12")
    print("linked 9")
    print("observed count 9 10")
    print("linked 10")
    print("observed count 10 5")
    print("linked back 5")
    print("observed count 5 6")
    print("unlinked 5")
    print("directional 12")
    print("1 2 ['a', 'b']")
    print("4 cfg")
    print("6")
    print("configured 6 cfg")
    print("app myapp ['--other'] 8")
    print("logger x")
