from g4f.api import create_app
app = create_app()
print(type(app).__name__)
routes = [getattr(r, "path", "?") for r in app.routes]
print("routes", len(routes))
print(routes[:10])
