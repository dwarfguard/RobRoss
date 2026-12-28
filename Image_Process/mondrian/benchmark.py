"""Measure paper-space travel on the A4 pen profile. No files or hardware written."""

from collections import Counter
import math
from pathlib import Path

from config_loader import load_config
from generate_painting_paths import build_commands, build_painting_paths
from mondrian_generator import build_painting_plan, generate_mondrian_layout
from path_optimizer import DEFAULT_CHAIN_TOLERANCE_MM
from path_validation import validate_painting_paths

PROFILE = Path(__file__).resolve().parents[2] / "configs/demo_v1_a4_pen.json"


def segments(paths):
    # Direction and order may change. Color, endpoints and multiplicity must agree.
    return Counter(
        (color, tuple(sorted((tuple(a), tuple(b)))))
        for color, points in paths
        for a, b in zip(points, points[1:])
    )


def join_offsets(before, after):
    """Cancel exact matches, then bound both endpoints of each remaining segment."""
    original, actual = segments(before), segments(after)
    remaining = list((actual - original).elements())
    offsets = []
    for color, (a, b) in (original - actual).elements():
        candidates = [
            (max(math.dist(a, x), math.dist(b, y)), i)
            for i, (ink, (u, v)) in enumerate(remaining) if ink == color
            for x, y in ((u, v), (v, u))
        ]
        if not candidates:
            raise ValueError("Missing segment or changed color")
        distance, index = min(candidates)
        if distance > DEFAULT_CHAIN_TOLERANCE_MM:
            raise ValueError(f"Join displaced an endpoint by {distance:.3f} mm")
        offsets.append(distance)
        remaining.pop(index)
    if remaining:
        raise ValueError("Unexpected extra segments")
    return offsets


def travel(paths):
    position = (0, 0)
    distance = 0.0
    for _, points in paths:
        distance += math.dist(position, points[0])
        position = points[-1]
    return distance


def measure(config, seed):
    rectangles, lines = generate_mondrian_layout(config, seed)
    plan = build_painting_plan(rectangles, lines, config, PROFILE, seed)
    baseline = [(op["color"], [op["from_mm"], op["to_mm"]])
                for op in plan["operations"]]
    commands = build_commands(plan, config["path_generation"])
    data = build_painting_paths(plan, commands, config, PROFILE, Path("painting_plan.json"))
    result = validate_painting_paths(data)
    if not result["passed"]:
        raise ValueError(f"Seed {seed}: {result['errors']}")
    planned = [(c["color"], c["points_mm"]) for c in commands if c["command"] == "paint_path"]
    if not baseline or len(planned) != sum(c["command"] == "lift_tool" for c in commands):
        raise ValueError(f"Seed {seed}: drawn geometry changed")
    return travel(baseline), travel(planned), len(baseline), len(planned), join_offsets(baseline, planned)


if __name__ == "__main__":
    config = load_config(PROFILE)
    runs = [measure(config, seed) for seed in range(100)]
    base, planned, lines, paths = map(sum, zip(*(row[:4] for row in runs)))
    offsets = [d for row in runs for d in row[4]]
    print("A4 monochrome | seeds 0-99 | creation order vs production planner")
    print(f"Adjusted segments: {len(offsets)}/{lines}, max endpoint shift "
          f"{max(offsets, default=0):.3f} mm (limit {DEFAULT_CHAIN_TOLERANCE_MM} mm)")
    print(f"Mean lifted XY travel: {base/len(runs):.2f} -> {planned/len(runs):.2f} mm "
          f"({100 * (1 - planned/base):.1f}% reduction overall)")
    print(f"Pen-down paths: {lines} -> {paths} total")
    print(f"Shorter travel in {sum(b < a for a, b, *_ in runs)}/{len(runs)} layouts")
    if planned >= base:
        raise SystemExit("No aggregate improvement over plan order")
