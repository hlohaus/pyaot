from g4f.gui import get_gui_app
app = get_gui_app()
print(type(app).__name__)
rules = sorted(str(r) for r in app.url_map.iter_rules())
print("rules", len(rules))
print(rules[:10])
