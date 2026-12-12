import json
import hashlib
import time

class ChainLogger:
    def __init__(self, path):
        self.path = path
        self.prev_hash = "0" * 64
        self.seq = 0

    def log(self, event_type, actor, payload):
        self.seq += 1
        entry = {
            "seq": self.seq,
            "timestamp": time.time(),
            "event_type": event_type,
            "actor": actor,
            "payload": payload,
            "prev_entry_hash": self.prev_hash
        }
        entry_str = json.dumps(entry, sort_keys=True)
        entry_hash = hashlib.sha256(entry_str.encode()).hexdigest()
        entry["entry_hash"] = entry_hash
        self.prev_hash = entry_hash
        
        with open(self.path, "a") as f:
            f.write(json.dumps(entry) + "\n")
