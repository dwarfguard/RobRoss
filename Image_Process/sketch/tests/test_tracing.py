"""Independent edge accounting for sketch skeletons."""

from collections import Counter
import unittest

import numpy as np

import context  # noqa: F401
from canny_edges import trace_skeleton
from path_ordering import travel_summary


def edges_in_mask(mask):
    # Enumerate each adjacency once using just the right and lower neighbors.
    edges = Counter()
    for y, x in zip(*np.nonzero(mask)):
        for dx, dy in [(1, 0), (-1, 1), (0, 1), (1, 1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < mask.shape[1] and ny < mask.shape[0] and mask[ny, nx]:
                edges[frozenset(((x, y), (nx, ny)))] += 1
    return edges


class TracingTests(unittest.TestCase):
    def test_empty_and_isolated_pixels(self):
        for mask in (np.zeros((3, 4), bool), np.array([[True, False, True]])):
            self.assertEqual(trace_skeleton(mask), [])

    def test_binary_byte_image_and_empty_shape(self):
        self.assertEqual(trace_skeleton(np.empty((0, 0), bool)), [])
        line = np.array([[255, 255, 255]], dtype=np.uint8)
        self.assertEqual(trace_skeleton(line), trace_skeleton(line > 0))

    def test_closed_diamond(self):
        mask = np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], dtype=bool)
        (points, closed), = trace_skeleton(mask)
        self.assertTrue(closed)
        self.assertEqual(points[0], points[-1])
        self.assertEqual(len(points), 5)

    def test_every_edge_once_on_random_masks(self):
        rng = np.random.default_rng(41)
        for trial in range(100):
            mask = rng.random((11, 15)) < rng.random()
            actual = Counter()
            for points, closed in trace_skeleton(mask):
                if closed:
                    self.assertEqual(points[0], points[-1])
                actual.update(frozenset(pair) for pair in zip(points, points[1:]))
            self.assertEqual(actual, edges_in_mask(mask), trial)

    def test_travel_report_handles_zero_baseline(self):
        self.assertNotIn("%", travel_summary(0, 0))
        self.assertIn("25.0% reduction", travel_summary(4, 3))
