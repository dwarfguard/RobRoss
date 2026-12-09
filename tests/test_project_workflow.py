"""Integration checks for the software-only maintenance workflow."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid

ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "tools/robross.py"


class ProjectWorkflowTests(unittest.TestCase):
    def invoke(self, *args, cwd=None):
        return subprocess.run([sys.executable, str(CLI), *args], cwd=cwd or ROOT,
                              capture_output=True, text=True, encoding="utf-8",
                              env=dict(os.environ, PYTHONUTF8="1"))

    def test_profile_listing_from_another_working_directory(self):
        with tempfile.TemporaryDirectory() as directory:
            result = self.invoke("profiles", cwd=directory)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("demo_v1_a4_pen", result.stdout)
        self.assertIn("line_art_ai_a4", result.stdout)

    def test_generate_valid_run_without_touching_reference_samples(self):
        reference = ROOT / "output/demo_v1_a4_pen/painting_paths.json"
        before = hashlib.sha256(reference.read_bytes()).hexdigest()
        output = ROOT / "output" / ("local_test_" + uuid.uuid4().hex)
        try:
            with tempfile.TemporaryDirectory() as directory:
                result = self.invoke("generate", "--seed", "123", "--output-dir", str(output), cwd=directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            paths = json.loads((output / "painting_paths.json").read_text(encoding="utf-8"))
            self.assertTrue(paths["validation"]["passed"])
            self.assertGreater(len(paths["commands"]), 0)
            self.assertEqual(paths["canvas"]["width_mm"], 210)
            self.assertTrue((output / "_config.json").is_file())
            self.assertEqual(before, hashlib.sha256(reference.read_bytes()).hexdigest())
            again = self.invoke("generate", "--output-dir", str(output))
            self.assertNotEqual(again.returncode, 0)
            self.assertIn("already contains a run", again.stderr)
        finally:
            # Only remove this test's freshly created, verified contained directory.
            if output.is_relative_to(ROOT / "output") and output.name.startswith("local_test_"):
                shutil.rmtree(output, ignore_errors=True)

    def test_reference_and_external_output_paths_are_rejected(self):
        for destination in ("output/demo_v1_a4_pen", "output/experiments/new", "../outside", "output"):
            with self.subTest(destination=destination):
                result = self.invoke("generate", "--output-dir", destination)
                self.assertEqual(result.returncode, 2, result.stderr)

    def test_paid_route_requires_explicit_opt_in(self):
        result = self.invoke("generate", "--profile", "gemini_mondrian_demo_a4")
        self.assertEqual(result.returncode, 2)
        self.assertIn("--allow-api", result.stderr)

    def test_unknown_profile_is_rejected_without_generating(self):
        result = self.invoke("generate", "--profile", "../../README")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown profile", result.stderr)


if __name__ == "__main__":
    unittest.main()
