"""Boundary checks for the A4 comparison metric."""

import unittest

import context  # noqa: F401
from benchmark import join_offsets, travel


class BenchmarkTests(unittest.TestCase):
    def test_travel_counts_approach_and_gap_only(self):
        paths = [("black", [(3, 4), (10, 4)]), ("black", [(10, 6), (100, 6)])]
        self.assertEqual(travel(paths), 7)

    def test_reversed_join_preserves_segments(self):
        lines = [("black", [(0, 0), (1, 0)]), ("black", [(1, 0), (1, 1)])]
        self.assertEqual(join_offsets(lines, [("black", [(1, 1), (1, 0), (0, 0)])]), [])

    def test_shift_is_reported_and_bounded(self):
        original = [("black", [(0, 0), (1, 0)])]
        self.assertEqual(join_offsets(original, [("black", [(0, 0), (1, 0.25)])]), [0.25])
        for changed in ([], original * 2, [("red", [(0, 0), (1, 0)])],
                        [("black", [(0, 0), (1, 0.51)])]):
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                join_offsets(original, changed)
