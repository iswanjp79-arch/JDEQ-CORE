class DelayedLabelJoiner:
    def __init__(self, label_delay_events: int = 500):
        self.label_delay_events = label_delay_events; self.predictions = {}; self.labels = {}; self.exceptions = []

    def register_prediction(self, prediction_id: str, event_sequence: int, predicted_class: int, predicted_score: float) -> None:
        self.predictions[prediction_id] = {"event_sequence": event_sequence, "predicted_class": predicted_class, "predicted_score": predicted_score, "available_at_seq": event_sequence + self.label_delay_events}

    def ingest_label(self, prediction_id: str, ground_truth: int, observed_sequence: int) -> bool:
        if prediction_id not in self.predictions:
            self.exceptions.append({"prediction_id": prediction_id, "reason": "UNKNOWN_PREDICTION_ID"}); return False
        if prediction_id in self.labels:
            self.exceptions.append({"prediction_id": prediction_id, "reason": "DUPLICATE_LABEL"}); return False
        pred = self.predictions[prediction_id]
        if observed_sequence < pred["available_at_seq"]:
            self.exceptions.append({"prediction_id": prediction_id, "reason": "FUTURE_LABEL_LEAKAGE_BLOCKED"}); return False
        self.labels[prediction_id] = {"ground_truth": ground_truth, "observed_sequence": observed_sequence}; return True

    def get_available_pairs(self, current_sequence: int, start_seq: int, end_seq: int) -> tuple[list[tuple[int, int]], int]:
        pairs = []; pending = 0
        for pid, pred in self.predictions.items():
            seq = pred["event_sequence"]
            if start_seq <= seq <= end_seq:
                lbl = self.labels.get(pid)
                if lbl is not None and lbl["observed_sequence"] <= current_sequence:
                    pairs.append((pred["predicted_class"], lbl["ground_truth"]))
                else: pending += 1
        return pairs, pending