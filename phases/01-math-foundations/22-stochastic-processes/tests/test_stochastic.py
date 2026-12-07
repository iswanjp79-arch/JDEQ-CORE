import unittest
import numpy as np
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from stochastic import *

class TestStochastic(unittest.TestCase):
    def test_random_walk_1d(self):
        w = random_walk_1d(10, seed=42)
        self.assertEqual(len(w), 11)
        self.assertEqual(w[0], 0)
        diffs = np.diff(w)
        self.assertTrue(np.all(np.abs(diffs) == 1))

    def test_random_walk_2d(self):
        w = random_walk_2d(10, seed=42)
        self.assertEqual(w.shape, (11, 2))

    def test_markov_chain(self):
        P = [[0.9, 0.1], [0.2, 0.8]]
        mc = MarkovChain(P)
        pi = mc.stationary_distribution("eigen")
        self.assertAlmostEqual(pi[0], 2/3, places=5)
        gap = spectral_gap(P)
        self.assertAlmostEqual(gap, 0.3, places=5)
        
        sim = mc.simulate(0, 10, seed=42)
        self.assertEqual(len(sim), 11)

    def test_langevin(self):
        grad_U = lambda x: x
        traj = langevin_dynamics(grad_U, [0.0], dt=0.01, temperature=1.0, n_steps=100, seed=42)
        self.assertEqual(traj.shape, (101, 1))

    def test_mh(self):
        target = lambda x: -0.5 * np.sum(x**2)
        samples, acc = metropolis_hastings(target, 1.0, [0.0], 1000, seed=42)
        self.assertEqual(len(samples), 1000)
        self.assertTrue(0 <= acc <= 1)

    def test_diffusion(self):
        betas = np.linspace(0.1, 0.9, 10)
        traj = diffusion_forward([1.0], betas, seed=42)
        self.assertEqual(traj.shape, (11, 1))
        
        x_denoised = diffusion_denoise(traj[-1], 0.5, np.zeros(1))
        self.assertEqual(x_denoised.shape, (1,))

if __name__ == '__main__':
    unittest.main()