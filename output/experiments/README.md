# Experimental Artwork Paths

Twelve root-level JSON artifacts were relocated here without changing a byte.
[manifest.json](manifest.json) records the old path, SHA-256, dimensions, style,
command count, and source commit for each. No inferred generating config was
invented. Paths supplied by external launch commands must be updated to this
directory. Historical absolute paths in evidence reports retain their original form.

| Group | Files | Status |
| --- | --- | --- |
| Baoshan | `baoshan*.json` | A4 and 525 x 375 variants; continuation/full/border variants preserved |
| Larger canvas border | `canvas_4k_landscape_border_paths.json` | 522.3 x 370.1 mm, distinct from nominal 525 x 375 paths; no stored validation block |
| Photo/sketch experiments | `haaland_4k.json`, `qwen_haaland.json`, `robot_detail.json`, `sketch_painting_paths.json` | Generating config/source provenance incomplete |
| Other artwork | `trace_borders.json`, `logo_path.json` | Kept for review; not promoted to baseline |

Do not resume a continuation file on hardware from its name alone: confirm the
physical pen state, prior command boundary, current pose and calibration.
