import bisect
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class FeatureDefinition:
    name: str
    entity: str
    aggregate: str
    window_days: Optional[int]
    default: float
    version: int = 1
    ttl_days: int = 30

    @property
    def ref(self) -> str:
        return f"{self.name}@{self.version}"

    def compute(self, events: list[dict], as_of_day: int) -> float:
        valid = [e for e in events if e["event_day"] <= as_of_day and e.get("created_day", 0) <= as_of_day]
        if self.window_days is not None:
            valid = [e for e in valid if e["event_day"] > as_of_day - self.window_days]
        if self.aggregate == "count":
            return float(len(valid))
        elif self.aggregate == "sum":
            return round(float(sum(e["amount"] for e in valid)), 2)
        elif self.aggregate == "days_since_last":
            last_event = max((e["event_day"] for e in valid), default=None)
            return float(as_of_day - last_event) if last_event is not None else self.default
        raise ValueError(f"Unknown aggregate: {self.aggregate}")

class FeatureRegistry:
    def __init__(self):
        self._defs: dict[str, FeatureDefinition] = {}

    def register(self, definition: FeatureDefinition) -> None:
        ref = definition.ref
        if ref in self._defs and self._defs[ref] != definition:
            raise ValueError(f"Conflict: {ref} definition mismatch.")
        self._defs[ref] = definition

    def get(self, ref: str) -> FeatureDefinition:
        if ref not in self._defs:
            raise ValueError(f"Feature {ref} not registered.")
        return self._defs[ref]

class OfflineStore:
    def __init__(self):
        self.rows: list[dict] = []

    def add(self, entity: str, event_day: int, created_day: int, ref: str, value: float) -> None:
        self.rows.append({"entity": entity, "event_day": event_day, "created_day": created_day, "values": {ref: value}})

    def get_pit_join(self, label_entity: str, label_day: int, ref: str, ttl_days: int) -> Optional[dict[str, float]]:
        # F-01 FIX: created_day <= label_day (bukan <= event_day)
        candidates = [
            r for r in self.rows
            if r["entity"] == label_entity 
            and r["event_day"] <= label_day 
            and r["created_day"] <= label_day
            and ref in r["values"]
        ]
        if not candidates:
            return None
        best = max(candidates, key=lambda r: r["event_day"])
        if label_day - best["event_day"] > ttl_days:
            return None
        return best["values"]

class OnlineStore:
    def __init__(self, ttl_days: int):
        self.ttl_days = ttl_days
        self._latest: dict[str, dict] = {}

    def write(self, entity: str, event_day: int, ref: str, value: float) -> None:
        key = f"{entity}:{ref}"
        if key not in self._latest or event_day >= self._latest[key]["event_day"]:
            self._latest[key] = {"event_day": event_day, "values": {ref: value}}

    def read(self, entity: str, now: int, ref: str) -> Optional[dict[str, float]]:
        key = f"{entity}:{ref}"
        row = self._latest.get(key)
        if row is None or row["event_day"] > now or now - row["event_day"] > self.ttl_days:
            return None
        return row["values"]

    def materialize(self, offline: OfflineStore, job_day: int) -> None:
        for row in offline.rows:
            if row["event_day"] <= job_day and row["created_day"] <= job_day:
                for ref, val in row["values"].items():
                    self.write(row["entity"], row["event_day"], ref, val)

def detect_skew(offline: dict, online: dict, features: list[str], tolerance: float = 1e-6) -> dict:
    # F-02 FIX: Terima N samples, bukan hanya 3
    if not offline or not online:
        return {"status": "INVALID_COMPARISON", "reason": "Empty sample"}
    if set(offline.keys()) != set(online.keys()):
        return {"status": "INVALID_COMPARISON", "reason": "Key mismatch"}
    results = {}
    for f in features:
        diffs = [abs(offline[k][f] - online[k][f]) for k in offline if f in offline[k] and f in online[k]]
        mismatches = sum(1 for d in diffs if d > tolerance)
        results[f] = {
            "mismatch_rate": mismatches / len(diffs) if diffs else 0.0,
            "mean_diff": sum(diffs) / len(diffs) if diffs else 0.0
        }
    return {"status": "OK", "results": results}

def backfill(registry: FeatureRegistry, ref: str, events: list[dict], days: list[int]) -> list[dict]:
    fd = registry.get(ref)
    rows = []
    for day in sorted(days):
        ent_events = [e for e in events if e["event_day"] <= day and e.get("created_day", 0) <= day]
        if not ent_events:
            continue
        entities = set(e["entity"] for e in ent_events)
        for ent in entities:
            ent_specific = [e for e in ent_events if e["entity"] == ent]
            val = fd.compute(ent_specific, day)
            rows.append({"entity": ent, "event_day": day, "created_day": day, "values": {fd.ref: val}})
    return rows