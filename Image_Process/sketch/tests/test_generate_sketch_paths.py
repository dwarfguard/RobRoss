import unittest

import context  # noqa: F401  (adds the sketch folder to sys.path)
from generate_sketch_paths import build_commands, build_painting_paths, render_svg, stroke_to_commands
from path_validation import validate_painting_paths

CONFIG = {
    "canvas": {"width_mm": 210.0, "height_mm": 297.0, "origin": "top-left"},
    "path_generation": {"tool_width_mm": 1.0},
}


class TestStrokeToCommands(unittest.TestCase):
    def test_line_is_one_continuous_path(self):
        commands = stroke_to_commands([(10, 10), (20, 10), (20, 30), (5, 40)], 1)
        self.assertEqual(
            [c["command"] for c in commands],
            ["move_to", "lower_tool", "paint_path", "lift_tool"],
        )
        self.assertEqual(commands[2]["points_mm"], [[10, 10], [20, 10], [20, 30], [5, 40]])

    def test_path_starts_where_the_pen_was_lowered(self):
        move, _, path, _ = stroke_to_commands([(1.234, 5.678), (9.876, 5.432)], 1)
        self.assertEqual([move["x_mm"], move["y_mm"]], path["points_mm"][0])

    def test_closed_loop_keeps_its_closing_point(self):
        loop = [(0, 0), (10, 0), (10, 10), (0, 0)]
        path = stroke_to_commands(loop, 1)[2]
        self.assertEqual(path["points_mm"][0], path["points_mm"][-1])
        self.assertEqual(len(path["points_mm"]), 4)

    def test_points_equal_after_rounding_are_collapsed(self):
        path = stroke_to_commands([(1, 1), (1.001, 1.001), (5, 5)], 1)[2]
        self.assertEqual(path["points_mm"], [[1, 1], [5, 5]])

    def test_line_with_no_length_is_dropped(self):
        self.assertEqual(stroke_to_commands([(1, 1), (1.001, 1)], 1), [])


class TestPaintingPaths(unittest.TestCase):
    def test_output_validates_and_previews_every_line(self):
        commands = build_commands([[(10, 10), (20, 10), (20, 20)], [(30, 30), (30, 60)]])
        paths = build_painting_paths(
            commands, CONFIG, "config.json", "image.png", {"baseline": 2.0, "optimized": 1.0}
        )
        result = validate_painting_paths(paths)
        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["warnings"], [])
        self.assertEqual(paths["debug"]["num_paint_path_commands"], 2)
        self.assertEqual(paths["debug"]["estimated_total_paint_distance_mm"], 50.0)
        self.assertEqual(render_svg(paths).count("<polyline"), 2)


if __name__ == "__main__":
    unittest.main()
