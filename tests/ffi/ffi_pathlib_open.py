import json
import os
import tempfile
from pathlib import Path

directory = tempfile.mkdtemp()
path = Path(directory) / "providers.json"
with open(path, "w") as stream:
    json.dump({"providers": {"example": {}}}, stream)
with open(path) as stream:
    print(json.load(stream))
path.unlink()
os.rmdir(directory)
