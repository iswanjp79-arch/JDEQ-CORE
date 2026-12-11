import json
from datetime import datetime, timezone

class JSONLTelemetry:
    def __init__(self, filepath: str, task_id: str, run_id: str):
        self.filepath = filepath; self.task_id = task_id; self.run_id = run_id; self.sequence = 0
    def emit(self, event_type: str, payload: dict) -> dict:
        self.sequence += 1
        rec = {"schema_version": "1.0", "task_id": self.task_id, "run_id": self.run_id, "sequence": self.sequence, "event_type": event_type, "timestamp_utc": datetime.now(timezone.utc).isoformat(), "payload": payload}
        with open(self.filepath, "a", encoding="utf-8") as fh: fh.write(json.dumps(rec, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n")
        return rec