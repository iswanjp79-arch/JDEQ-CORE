import json

def serialize_model(weights: list[float], bias: float) -> str:
    return json.dumps({"weights": weights, "bias": bias})

def deserialize_model(data: str) -> dict:
    parsed = json.loads(data)
    if "weights" not in parsed or "bias" not in parsed:
        raise ValueError("Invalid model format")
    return parsed
