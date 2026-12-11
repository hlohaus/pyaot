# Auto-bundled g4f itself (foreign import g4f.errors) plus its
# minimum-requirements transitive deps. Run isolated, offline.
import g4f.errors
e = g4f.errors.ProviderNotFoundError("nope")
print(type(e).__name__, str(e))
print(issubclass(g4f.errors.ProviderNotFoundError, Exception))
