# Generated artifacts

Run `python generate_output_gallery.py` from the root and open `output/index.html`
in your browser. Use the [offline demo](../docs/guides/getting-started.md#offline-demo)
to add a fresh preview without installing image dependencies.

Committed paths are reference data, not general permission for hardware motion.
Stored `validation.passed` fields describe generation-time validation and must
not be read as a current hardware qualification result.

| Location | Role | Policy |
| --- | --- | --- |
| `<profile-name>/` | Reference paths/previews for `configs/*.json` | Intentionally tracked; do not overwrite casually |
| `local_preview_<id>/` | Verified A4 drawing from `demo` | Ignored, one folder per run |
| `local_<profile-name>/` | New wrapper-generated local run with `_config.json` | Ignored; reproducible preview workspace |
| `local_failed/<id>/` | Incomplete CLI outputs retained for diagnosis | Ignored and excluded from the gallery |
| `upload_*/` | Local web-panel uploads and runs | Ignored; contains user inputs |
| [experiments/](experiments/README.md) | Ad hoc artwork and larger-canvas paths without complete provenance | Preserved bytes; manifest records old paths and hashes |
| `gemini_mondrian_minions_a4/` | Older orphan sample with no matching config | Retained in place pending owner provenance decision; not listed by config-based gallery |
| `robot_path.json` | Historical A4 artwork/diagnostic input still named by the painter guide | Stable path retained |
| `arm_tracking_*_paths.json` | Direction/reversal/curve hover fixtures | Stable paths retained for the hardware guide |
| `curve_test_paths.json`, `curve_test_preview.svg` | Historical contact test fixture | Retained stable paths; generator now writes profile-local files |
| `line_art_line_39_repro_paths.json` | Reproduction fixture | Retained stable path |
| `index.html` | Ignored local gallery with run names and summaries | Regenerate with `python generate_output_gallery.py` |

`generate_curve_test.py --config configs/demo_v1_a4_pen.json` writes into
`output/demo_v1_a4_pen/`, so newly generated curve files are profile-local.
The hardware procedure now distinguishes those files from retained root fixtures.
