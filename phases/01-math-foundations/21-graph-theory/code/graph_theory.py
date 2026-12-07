import numpy as np
from collections import deque

class Graph:
    def __init__(self, n):
        if n <= 0: raise ValueError("Nodes > 0")
        self.n = n
        self.adj = {i: [] for i in range(n)}
    def add_edge(self, u, v, w=1.0):
        if u < 0 or u >= self.n or v < 0 or v >= self.n: raise ValueError("Node out of bounds")
        self.adj[u].append((v, w))
        self.adj[v].append((u, w))
    def bfs(self, start):
        if start < 0 or start >= self.n: raise ValueError("Invalid start")
        visited, order = set([start]), []
        q = deque([start])
        while q:
            u = q.popleft()
            order.append(u)
            for v, _ in self.adj[u]:
                if v not in visited:
                    visited.add(v)
                    q.append(v)
        return order