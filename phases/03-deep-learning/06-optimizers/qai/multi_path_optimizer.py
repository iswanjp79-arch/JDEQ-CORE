from core.network import OptimizerComparisonNetwork
from core.optimizers import SGD, Momentum, Adam, AdamW

def evaluate_candidates():
    net = OptimizerComparisonNetwork()
    candidates = [
        ("SGD", SGD(lr=0.1)),
        ("Momentum", Momentum(lr=0.1)),
        ("Adam", Adam(lr=0.01)),
        ("AdamW", AdamW(lr=0.01))
    ]
    results = []
    for cid, opt in candidates:
        losses = net.train(opt, epochs=10)
        results.append({"candidate_id": cid, "final_loss": losses[-1]})
    results.sort(key=lambda x: x["final_loss"])
    return results
