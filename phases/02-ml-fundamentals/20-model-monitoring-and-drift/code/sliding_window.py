from collections import deque

class SlidingWindow:
    def __init__(self, size: int):
        if size <= 0: raise ValueError("size > 0")
        self.size = size; self.buf = deque(maxlen=size)
    def add(self, item) -> None: self.buf.append(item)
    def get_data(self) -> list: return list(self.buf)

class TumblingWindow:
    def __init__(self, size: int):
        if size <= 0: raise ValueError("size > 0")
        self.size = size; self.buf = []
    def add(self, item) -> list | None:
        self.buf.append(item)
        if len(self.buf) == self.size:
            out = list(self.buf); self.buf.clear(); return out
        return None