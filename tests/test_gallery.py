"""Exercise the static gallery and panel against isolated local outputs."""

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "webapp"))
import app as panel

gallery = panel.generate_output_gallery


class GalleryTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        settings = patch.multiple(gallery, OUTPUT_DIR=self.root, CONFIGS_DIR=self.root / "profiles")
        settings.start()
        self.addCleanup(settings.stop)
        self.addCleanup(gallery._summary.cache_clear)
        self.run_dir = self.root / "local_test"
        self.run_dir.mkdir()
        self.config = self.run_dir / "_config.json"
        self.config.write_text(json.dumps({"output": {"painting_paths_file": "paths.json"}}))
        self.paths = self.run_dir / "paths.json"
        self.paths.write_text(json.dumps({"style": "one", "commands": [{"command": "lift_tool"}]}))

    def test_summary_cache_drops_commands_and_refreshes_after_rewrite(self):
        card, = gallery.collect_runs()
        self.assertNotIn("commands", card["painting_paths"])
        hits = gallery._summary.cache_info().hits
        self.assertEqual(gallery.collect_runs(), [card])
        self.assertEqual(gallery._summary.cache_info().hits, hits + 1)
        self.paths.write_text(json.dumps({"style": "revised", "commands": []}))
        self.assertEqual(gallery.collect_runs()[0]["painting_paths"]["style"], "revised")
        self.paths.unlink()
        self.assertEqual(gallery.collect_runs(), [])

    def test_partial_run_does_not_break_other_cards(self):
        bad = self.root / "local_incomplete"
        bad.mkdir()
        (bad / "_config.json").write_text(self.config.read_text())
        for malformed in ("{", "[]", '{"commands":[],"canvas":null}'):
            (bad / "paths.json").write_text(malformed)
            with self.assertLogs(level="WARNING"):
                self.assertEqual([c["name"] for c in gallery.collect_runs()], ["local_test"])

    def test_panel_serves_generated_artifacts_only(self):
        client = panel.app.test_client()
        (self.run_dir / "upload_photo.png").write_bytes(b"private")
        with client.get("/output/local_test/paths.json") as response:
            self.assertEqual(response.status_code, 200)
        for name in ("_config.json", "upload_photo.png", "nested/paths.json"):
            self.assertEqual(client.get("/output/local_test/" + name).status_code, 404)
        self.config.write_text(json.dumps({"output": {"painting_paths_file": "../other.json"}}))
        self.assertEqual(client.get("/output/local_test/paths.json").status_code, 404)
