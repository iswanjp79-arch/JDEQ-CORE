import unittest
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'code')))
from graph_theory import Graph

class TestGraph(unittest.TestCase):
    def test_bfs(self):
        g = Graph(3)
        g.add_edge(0, 1)
        g.add_edge(1, 2)
        self.assertEqual(g.bfs(0), [0, 1, 2])

if __name__ == '__main__': unittest.main()