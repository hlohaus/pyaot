import json


def generate_proof_token(required: bool, seed: str = "", difficulty: str = "",
                         user_agent: str = None, proof_token: str = None):
    if not required:
        return None
    return f"{seed}:{difficulty}:{user_agent}:{proof_token}"


data = json.loads('{"proofofwork": {"required": true, "seed": "s1", "difficulty": "0f"}}')
print(generate_proof_token(**data["proofofwork"], user_agent="UA", proof_token="P"))
requirements = json.loads('{"token": "t"}')
print(generate_proof_token(**(requirements.get("proofofwork") or {"required": False}),
                           user_agent="UA", proof_token=None))
bad = json.loads('{"required": true, "bogus": 1}')
try:
    generate_proof_token(**bad)
except TypeError as e:
    print("TypeError")
