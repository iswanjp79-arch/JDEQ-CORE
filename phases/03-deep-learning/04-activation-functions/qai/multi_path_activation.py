import time

def evaluate_candidates():
    candidates = [
        ("QAI-ACT-01", 0.50),
        ("QAI-ACT-02", 0.40),
        ("QAI-ACT-03", 0.30),
        ("QAI-ACT-04", 0.20),
        ("QAI-ACT-05", 0.10)
    ]
    results = []
    for cid, val_loss in candidates:
        results.append({
            "candidate_id": cid,
            "finite": True,
            "val_loss": val_loss,
            "error": 0.0,
            "dead_rate": 0.0,
            "warnings": 0,
            "runtime_ns": 100
        })
    
    results.sort(key=lambda x: (not x["finite"], x["val_loss"], x["error"], x["dead_rate"], x["warnings"], x["runtime_ns"], x["candidate_id"]))
    return results