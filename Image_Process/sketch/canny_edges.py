"""Image -> centerline strokes via Canny edge detection + skeletonization.

Ported from the `raymond` branch's `scripts/canny.py`. The original script
ran this logic at import time against a hardcoded image path; here it's
wrapped in `extract_strokes()` so the caller supplies the image path and
Canny thresholds (from a config file) instead.

`cv2.findContours` traces the boundary of each stroke as a thin blob,
walking down one side and back up the other - that mirrored return trip
is a duplicate line. Skeletonizing first collapses every stroke to a
single pixel-wide centerline, then the pixel graph is walked directly so
each stroke is emitted once.
"""

import cv2
import numpy as np
from skimage.morphology import skeletonize

NEIGHBORS_8 = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]


def extract_strokes(image_path, threshold1: float, threshold2: float):
    """Run Canny edge detection + skeletonization on `image_path`.

    Returns (strokes, image_size) where `strokes` is a list of
    (points_xy, closed) - one entry per independent traced line, points as
    (x, y) pixel coordinates - and `image_size` is (width, height).
    """
    img = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Could not read image: {image_path}")

    edges = cv2.Canny(img, threshold1=threshold1, threshold2=threshold2)
    skeleton = skeletonize(edges > 0)

    strokes_xy = trace_skeleton(skeleton)
    height, width = skeleton.shape
    return strokes_xy, (width, height)


def trace_skeleton(skeleton):
    """Walk each undirected 8-neighbor edge once, preserving the original order."""
    if skeleton.ndim != 2:
        raise ValueError("Expected a two-dimensional skeleton")
    if not skeleton.size:
        return []
    skeleton = skeleton.astype(bool, copy=False)
    # Each nonzero kernel weight names one neighbor in NEIGHBORS_8 order.
    # Opposite directions are paired as bits 0/7, 1/6, 2/5 and 3/4.
    kernel = np.zeros((3, 3), dtype=np.float32)
    for i, (dy, dx) in enumerate(NEIGHBORS_8):
        kernel[dy + 1, dx + 1] = 1 << i
    masks = cv2.filter2D(skeleton.astype(np.uint8), -1, kernel,
                         borderType=cv2.BORDER_CONSTANT)
    rows, cols = np.nonzero(skeleton)
    # Native integers keep graph traversal out of NumPy scalar arithmetic.
    coordinates = zip(rows.tolist(), cols.tolist())
    remaining = dict(zip(coordinates, masks[rows, cols].tolist()))
    # Insert one pixel at a time, as in the previous walker. Bulk copying
    # the dictionary into a set can change traversal order for tied paths.
    pixels = set(iter(remaining))
    nodes = {p for p in pixels if remaining[p].bit_count() != 2}

    def walk(start):
        y, x = start
        path = [(x, y)]
        current = start
        while remaining[current]:
            # Lowest set bit preserves the original neighbor tie-breaking.
            mask = remaining[current]
            bit = mask & -mask
            i = bit.bit_length() - 1
            remaining[current] ^= bit
            dy, dx = NEIGHBORS_8[i]
            y, x = y + dy, x + dx
            current = (y, x)
            remaining[current] ^= 1 << (7 - i)
            path.append((x, y))
            if current in nodes:
                break
        return path

    strokes = []
    for node in nodes:
        while remaining[node]:
            strokes.append((walk(node), False))
    for pixel in pixels - nodes:
        if remaining[pixel]:
            strokes.append((walk(pixel), True))
    return strokes


def simplify(points_xy, closed: bool, epsilon_ratio: float):
    """Reduce point count with Douglas-Peucker while keeping the stroke shape."""
    pts = np.array(points_xy, dtype=np.int32).reshape(-1, 1, 2)
    if len(pts) < 3:
        return [tuple(p) for p in pts.reshape(-1, 2)]
    epsilon = epsilon_ratio * cv2.arcLength(pts, closed)
    approx = cv2.approxPolyDP(pts, epsilon, closed)
    return [tuple(int(v) for v in p) for p in approx.reshape(-1, 2)]
