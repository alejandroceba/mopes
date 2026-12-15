"""Public tests for exercises 02 and 03: capacity-constrained customer segmentation."""
import itertools
import os
from pathlib import Path
import sys
import unittest
import numpy as np
from scipy.spatial.distance import cdist

ROOT = Path(__file__).resolve().parents[1]
# Reference solution in the instructor repository, templates in a student package.
SOLUTIONS = ROOT/"lecturer"/"solutions"
DEFAULT = SOLUTIONS if SOLUTIONS.is_dir() else ROOT/"student_templates"
sys.path.insert(0, os.environ.get("MOPES_SOLUTION_DIR", str(DEFAULT)))
from segmentation import (greedy_medoids, regret_assignment, improve_segments,
                                            balanced_assignment, metaheuristic)


def instance(n=12, seed=0):
    x = np.random.default_rng(seed).normal(size=(n, 3))
    return x, cdist(x, x, "sqeuclidean")


def cost(d, medoids, labels):
    return float(d[np.arange(len(d)), np.asarray(medoids)[labels]].sum())


class Heuristics(unittest.TestCase):
    def test_greedy_medoids_build(self):
        x = np.array([[0.], [1.], [8.], [9.]])
        np.testing.assert_array_equal(sorted(greedy_medoids(cdist(x, x, "sqeuclidean"), 2)), [1, 2])

    def test_greedy_medoids_distinct_and_deterministic(self):
        _, d = instance()
        m = greedy_medoids(d, 3)
        self.assertEqual(len(set(m)), 3)
        np.testing.assert_array_equal(m, greedy_medoids(d, 3))

    def test_regret_assignment_feasible(self):
        _, d = instance()
        medoids = greedy_medoids(d, 3)
        labels, value = regret_assignment(d, medoids)
        self.assertEqual(np.bincount(labels, minlength=3).tolist(), [4, 4, 4])
        np.testing.assert_array_equal(labels[medoids], [0, 1, 2])
        self.assertAlmostEqual(value, cost(d, medoids, labels))
        self.assertGreaterEqual(value, balanced_assignment(d, medoids)[1] - 1e-9)
        labels, _ = regret_assignment(d, medoids, capacity=5)
        self.assertLessEqual(np.bincount(labels).max(), 5)

    def test_regret_prefers_large_regret(self):
        # Customer 3 has nowhere else to go cheaply; it must not lose its slot.
        d = np.array([[0, 9, 1, 1], [9, 0, 9, 9], [1, 9, 0, 5], [1, 9, 5, 0]], dtype=float)
        d[1, 2] = d[2, 1] = 2
        labels, _ = regret_assignment(d, [0, 1])
        self.assertEqual(labels[3], 0)
        self.assertEqual(labels[2], 1)

    def test_improve_segments(self):
        _, d = instance(15, 3)
        medoids = greedy_medoids(d, 3)
        labels, start = regret_assignment(d, medoids)
        r = improve_segments(d, medoids, labels)
        self.assertEqual(np.bincount(r["labels"]).tolist(), np.bincount(labels).tolist())
        self.assertLessEqual(r["objective"], start + 1e-9)
        self.assertTrue(np.all(np.diff(r["trace"]) <= 1e-9))
        np.testing.assert_array_equal(r["labels"][r["medoids"]], np.arange(3))
        self.assertAlmostEqual(r["objective"], cost(d, r["medoids"], r["labels"]))


class Metaheuristic(unittest.TestCase):
    def test_balanced_assignment_exhaustive(self):
        x = np.array([[0.], [1.], [8.], [9.]])
        d = cdist(x, x, "sqeuclidean")
        labels, score = balanced_assignment(d, [0, 3])
        # Enumerate every equal split that keeps medoid 0 left and medoid 3 right.
        exact = min(sum(d[i, 0 if i in left else 3] for i in range(4))
                    for left in itertools.combinations(range(4), 2) if 0 in left and 3 not in left)
        self.assertEqual(score, exact)
        self.assertEqual(np.bincount(labels).tolist(), [2, 2])

    def test_balanced_assignment_keeps_medoids_in_their_teams(self):
        # Squared distances violate the triangle inequality: plain slots per medoid would put
        # medoid 2 (at 1) into the team of medoid 3 (at 2) and both customers at 0 into team 0
        # (cost 3), so medoid 2 would not belong to its own team.
        x = np.array([[0.], [0.], [1.], [2.]])
        d = cdist(x, x, "sqeuclidean")
        labels, score = balanced_assignment(d, [2, 3])
        np.testing.assert_array_equal(labels[[2, 3]], [0, 1])
        self.assertEqual(np.bincount(labels).tolist(), [2, 2])
        self.assertAlmostEqual(score, 5.0)

    def test_metaheuristic_feasible_reproducible_and_monotone(self):
        x, d = instance(12, 5)
        a, b = metaheuristic(x, 3, 100, 42), metaheuristic(x, 3, 100, 42)
        np.testing.assert_array_equal(a["medoids"], b["medoids"])
        self.assertEqual(len(set(int(m) for m in a["medoids"])), 3)
        self.assertEqual(np.bincount(a["labels"], minlength=3).tolist(), [4, 4, 4])
        np.testing.assert_array_equal(a["labels"][np.asarray(a["medoids"])], np.arange(3))
        self.assertAlmostEqual(a["objective"], cost(d, a["medoids"], a["labels"]))
        trace = np.asarray(a["trace"])
        self.assertTrue(np.all(np.diff(trace[:, 2]) <= 1e-12))
        self.assertAlmostEqual(trace[-1, 2], a["objective"])

    def test_metaheuristic_returns_best_visited(self):
        x, d = instance(12, 7)
        r = metaheuristic(x, 3, 50, 1, initial=greedy_medoids(d, 3))
        trace = np.asarray(r["trace"])
        self.assertLessEqual(r["objective"], trace[:, 1].min() + 1e-9)

    def test_invalid(self):
        with self.assertRaises(ValueError): balanced_assignment(np.zeros((4, 4)), [0, 0])
        with self.assertRaises(ValueError): metaheuristic(np.zeros((5, 2)), 2)
        with self.assertRaises(ValueError): regret_assignment(np.zeros((4, 4)), [0, 1], capacity=1)


if __name__ == "__main__":
    unittest.main()
