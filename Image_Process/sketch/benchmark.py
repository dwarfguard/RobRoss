"""Time image loading through raw sketch extraction without writing paths."""

import argparse
from pathlib import Path
from statistics import median
from time import perf_counter

from canny_edges import extract_strokes


def measure(image, repeats):
    times = []
    reference = None
    for _ in range(repeats):
        start = perf_counter()
        strokes, size = extract_strokes(image, 100, 200)
        times.append(perf_counter() - start)
        if reference is None:
            reference = strokes
        elif strokes != reference:
            raise ValueError(f"Unstable trace for {image.name}")
        del strokes
    print(f"{image.name} ({size[0]} x {size[1]})  "
          f"{len(reference)} strokes  {median(times) * 1000:.1f} ms median")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeats", type=int, default=3)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    assets = Path(__file__).resolve().parents[1] / "assets"
    for name in ("apple.png", "hinton.png", "baoshan.jfif"):
        measure(assets / name, args.repeats)
