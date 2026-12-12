from core.network import Trainer

def evaluate_candidates():
    results = []
    net1 = Trainer.train_xor(epochs=1000, lr=1.0)
    results.append(("C1_lr1.0", net1([1.0, 0.0]).data))
    net2 = Trainer.train_xor(epochs=1000, lr=0.1)
    results.append(("C2_lr0.1", net2([1.0, 0.0]).data))
    return results
