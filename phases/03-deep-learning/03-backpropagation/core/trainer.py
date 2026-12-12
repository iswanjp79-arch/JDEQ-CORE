from core.network import Trainer

def run_xor():
    net = Trainer.train_xor(epochs=1000, lr=1.0)
    res = []
    for x, _ in [([0.0,0.0], 0), ([0.0,1.0], 1), ([1.0,0.0], 1), ([1.0,1.0], 0)]:
        pred = net(x).data
        res.append(1 if pred > 0.5 else 0)
    assert res == [0, 1, 1, 0], f"XOR failed: {res}"
    return res

def run_circle():
    net = Trainer.train_circle(epochs=2000, lr=0.5)
    pred = net([0.5, 0.5]).data
    assert 0.0 <= pred <= 1.0, f"Circle output out of bounds: {pred}"
    return True

if __name__ == "__main__":
    run_xor()
    run_circle()
