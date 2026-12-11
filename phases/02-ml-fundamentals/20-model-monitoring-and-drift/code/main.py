import argparse
import json
import random
from drift_monitor import DriftMonitor
from delayed_labels import DelayedLabelJoiner

def generate_synthetic_stream(seed: int = 42, total_events: int = 9000) -> list[dict]:
    rng = random.Random(seed); events = []
    for seq in range(total_events):
        if seq < 3000: amount, weights, boundary = rng.gauss(100.0, 20.0), [0.35, 0.15, 0.50], 120.0
        elif seq < 5000: amount, weights, boundary = rng.gauss(118.0, 24.0), [0.60, 0.10, 0.30], 120.0
        elif seq < 6500: amount, weights, boundary = rng.gauss(100.0, 20.0), [0.35, 0.15, 0.50], 120.0
        else: amount, weights, boundary = rng.gauss(100.0, 20.0), [0.35, 0.15, 0.50], 105.0
        channel = rng.choices(["app", "store", "web"], weights=weights)[0]
        events.append({"prediction_id": f"PRED-{seq:06d}", "sequence": seq, "amount": amount, "channel": channel, "label": 1 if amount > boundary else 0})
    return events

def run_benchmark(seed: int = 42) -> dict:
    events = generate_synthetic_stream(seed=seed, total_events=9000)
    threshold = 120.0; delay = 500; win_size = 500; step = 250
    joiner = DelayedLabelJoiner(label_delay_events=delay)
    for ev in events:
        pred_cls = 1 if ev["amount"] > threshold else 0
        joiner.register_prediction(ev["prediction_id"], ev["sequence"], pred_cls, ev["amount"] / 200.0)
        arr = ev["sequence"] + delay
        if arr < len(events): joiner.ingest_label(ev["prediction_id"], ev["label"], arr)
    ref_events = events[:3000]
    ref_acc = sum(1 for e in ref_events if (1 if e["amount"] > threshold else 0) == e["label"]) / len(ref_events)
    monitor = DriftMonitor(ref_amounts=[e["amount"] for e in ref_events], ref_channels=[e["channel"] for e in ref_events], ref_accuracy=ref_acc)
    rows = []
    for end_seq in range(3000, 9001, step):
        start_seq = end_seq - win_size
        win = events[start_seq:end_seq]
        pairs, pending = joiner.get_available_pairs(current_sequence=end_seq, start_seq=start_seq, end_seq=end_seq - 1)
        res = monitor.evaluate_window([e["amount"] for e in win], [e["channel"] for e in win], pairs)
        res["window_end"] = end_seq; res["pending_labels"] = pending; rows.append(res)
    return {"seed": seed, "total_events": len(events), "reference_accuracy": round(ref_acc, 4), "windows_evaluated": len(rows), "alerts": [{"window_end": r["window_end"], "states": r["states"], "triage": r["triage"]} for r in rows if "ALERT" in r["states"].values() or "RESOLVED" in r["states"].values()]}

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="P02L20 Drift & Concept Guard")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    print(json.dumps(run_benchmark(seed=args.seed), indent=2, sort_keys=True))