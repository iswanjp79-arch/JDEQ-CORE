import os
import sys
import platform
from typing import List, Dict, Any, Optional

class TreeLIndexer:
    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        self.index: Dict[str, str] = {}
        self.sorted_keys: List[str] = []

    def scan_tree_l(self) -> Dict[str, str]:
        if not os.path.isdir(self.root_dir):
            raise ValueError("Root directory does not exist.")
        index = {}
        for root, dirs, files in os.walk(self.root_dir):
            for d in dirs:
                full_path = os.path.join(root, d)
                rel_path = os.path.relpath(full_path, self.root_dir).replace('\\', '/')
                if rel_path in index:
                    raise ValueError(f"Collision detected: {rel_path}")
                index[rel_path] = "DIR"
            for f in files:
                full_path = os.path.join(root, f)
                rel_path = os.path.relpath(full_path, self.root_dir).replace('\\', '/')
                if rel_path in index:
                    raise ValueError(f"Collision detected: {rel_path}")
                index[rel_path] = "FILE"
        self.index = index
        self.sorted_keys = sorted(list(index.keys()))
        return self.index

    def binary_search_lookup(self, target: str) -> Optional[str]:
        low = 0
        high = len(self.sorted_keys) - 1
        while low <= high:
            mid = (low + high) // 2
            mid_val = self.sorted_keys[mid]
            if mid_val == target:
                return self.index[mid_val]
            elif mid_val < target:
                low = mid + 1
            else:
                high = mid - 1
        return None

def extract_requirements() -> Dict[str, Any]:
    return {
        "os": platform.system(),
        "python_version": platform.python_version(),
        "cpu_cores": os.cpu_count(),
        "architecture": platform.machine()
    }