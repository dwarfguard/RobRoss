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
from unittest.mock import patch
from types import SimpleNamespace
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "webapp"))
import app as panel
import check_repository
import robross

CLI = ROOT / "tools/robross.py"


class ProjectWorkflowTests(unittest.TestCase):
    def invoke(self, *args, cwd=None):
        return subprocess.run([sys.executable, str(CLI), *args], cwd=cwd or ROOT,
                              capture_output=True, text=True, encoding="utf-8",
                              env=dict(os.environ, PYTHONUTF8="1"))

    def test_demo_repeats_without_overwriting_and_opens_only_on_request(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "output").mkdir()
            shutil.copytree(ROOT / "configs", root / "configs")
            profile = "demo_v1_a4_pen"
            reference = root / "output" / profile
            reference.mkdir()
            shutil.copyfile(ROOT / "output" / profile / "painting_paths.json",
                            reference / "painting_paths.json")
            # Run the real scripts against a disposable checkout.
            shutil.copytree(ROOT / "Image_Process/mondrian", root / "Image_Process/mondrian",
                            ignore=shutil.ignore_patterns("__pycache__"))
            with patch.object(robross, "ROOT", root), patch("webbrowser.open") as launch:
                self.assertEqual(robross.demo(), 0)
                launch.assert_not_called()
                self.assertEqual(robross.demo(open_preview=True), 0)
                previews = list(root.glob("output/local_preview_*/path_animation.svg"))
                self.assertEqual(len(previews), 2)
                launch.assert_called_once()
                self.assertIn(launch.call_args.args[0], [p.as_uri() for p in previews])
                (reference / "painting_paths.json").write_text('{"commands":[]}')
                with self.assertRaisesRegex(ValueError, "differ"):
                    robross.demo(open_preview=True)
                launch.assert_called_once()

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
            self.assertEqual(paths["commands"], json.loads(reference.read_text())["commands"])
            self.assertIn(hashlib.sha256((output / "painting_paths.json").read_bytes()).hexdigest(), result.stdout)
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
        for destination in ("output/demo_v1_a4_pen", "output/experiments/new", "../outside", "output", "output/local_test/nested", "output/upload_1_sketch"):
            with self.subTest(destination=destination):
                result = self.invoke("generate", "--output-dir", destination)
                self.assertEqual(result.returncode, 2, result.stderr)

    def test_failed_run_can_be_retried_without_losing_diagnostics(self):
        args = SimpleNamespace(profile="demo_v1_a4_pen", output_dir=None, seed=123, source=None)
        config = robross.profile_config(args.profile)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            (root / "output").mkdir()
            with (
                patch.object(robross, "ROOT", root),
                patch.object(robross, "profile_config", return_value=config),
                patch.object(robross, "run", return_value=1),
                patch("sys.stderr"),
            ):
                for _ in range(2):
                    self.assertEqual(robross.generate(args), 1)
                self.assertEqual(len(list(root.glob("output/local_failed/*/_config.json"))), 2)

    def test_navigation_checks_nested_links_and_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "README.md"
            path.write_text("# Run the Demo\n[![image](missing.svg)](guide.md)\n"
                            "[demo](#run-the-demo) [old](#old)")
            errors = list(check_repository.markdown_errors(path))
            self.assertEqual(len(errors), 3)
            for target in ("missing.svg", "guide.md", "#old"):
                self.assertTrue(any(target in error for error in errors))

    def test_missing_worktree_file_fails_check(self):
        with patch.object(check_repository, "repository_files", return_value=["missing.cpp"]), patch("sys.stderr"):
            self.assertEqual(check_repository.check(), 1)

    def test_offline_images_generate_discoverable_previews(self):
        for profile in ("sketch_demo_a4", "image_to_mondrian_demo_a4", "line_art_demo_a4"):
            with self.subTest(profile=profile), tempfile.TemporaryDirectory(dir=ROOT / "output", prefix="local_test_") as tmp:
                output = Path(tmp)
                output.rmdir()  # generator takes exclusive ownership of a new directory
                result = self.invoke("generate", "--profile", profile, "--output-dir", str(output))
                self.assertEqual(result.returncode, 0, result.stderr)
                runs = panel.generate_output_gallery.collect_runs()
                run = next(r for r in runs if r["name"] == output.name)
                files = run["files"]
                paths = json.loads((output / files["paths_json"]).read_text(encoding="utf-8"))
                self.assertTrue(paths["commands"])
                self.assertTrue(paths["validation"]["passed"])
                self.assertTrue(ElementTree.parse(output / files["path_preview_svg"]).getroot().tag.endswith("svg"))

    def test_panel_routes_match_manifest(self):
        routes = robross.MANIFEST["routes"]
        adapters = panel.route_adapters.ROUTE_ADAPTERS
        self.assertEqual(set(routes), set(adapters))
        for key, adapter in adapters.items():
            self.assertEqual([step[0] for step in adapter["steps"]], routes[key]["scripts"])
            template = robross.profile_config(Path(adapter["template_config"]).stem)
            self.assertEqual(template["style"], key)
            self.assertEqual("source_image" in template, adapter["needs_source_image"])

    def test_panel_read_only_references_and_api_consent(self):
        client = panel.app.test_client()
        html = client.get("/")
        self.assertEqual(html.status_code, 200)
        self.assertNotIn(b"/output/demo_v1_a4_pen/delete", html.data)
        with client.get("/output/demo_v1_a4_pen/path_preview.svg") as response:
            self.assertEqual(response.status_code, 200)
        with patch.object(panel.shutil, "rmtree") as remove, patch.object(panel.generate_output_gallery, "main"):
            for name in ("experiments", "demo_v1_a4_pen", "local_demo_v1_a4_pen", "upload_1_sketch"):
                self.assertEqual(client.post(f"/output/{name}/delete").status_code, 400)
            remove.assert_not_called()
        with patch.object(panel.route_adapters, "run_route") as run:
            self.assertEqual(client.post("/process", data={"route": "gemini_mondrian"}).status_code, 400)
            run.assert_not_called()

    def test_panel_can_delete_only_matching_upload(self):
        gallery = panel.generate_output_gallery
        with tempfile.TemporaryDirectory() as tmp, patch.object(gallery, "OUTPUT_DIR", Path(tmp)), patch.object(gallery, "main"):
            upload = Path(tmp) / "upload_123_mondrian"
            upload.mkdir()
            client = panel.app.test_client()
            for directory, status in (("output/experiments", 400), ("output/" + upload.name, 303)):
                (upload / "_config.json").write_text(json.dumps({"output": {"directory": directory}}))
                self.assertEqual(client.post(f"/output/{upload.name}/delete").status_code, status)
            self.assertFalse(upload.exists())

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
