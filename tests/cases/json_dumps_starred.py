import json

uploaded = []
uploaded.append({"type": "image", "url": "https://x/y.png"})
prompt = "hi"
print(json.dumps({"event": "send", "content": [*uploaded, {"type": "text", "text": prompt}], "mode": "chat"}))
print(json.dumps({"content": [*[], {"type": "text", "text": prompt}]}, indent=2))
