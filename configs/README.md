# Artwork Profiles

These JSON files describe artwork geometry and generation, not robot calibration.
Run `python tools/robross.py profiles` for the current profile list.
The wrapper uses separate local output folders; direct route CLIs write the
configured reference location unless you supply a modified local config.

| Profile | Route | Canvas (mm) | Purpose |
| --- | --- | --- | --- |
| [demo_v1_a4_pen](demo_v1_a4_pen.json) | mondrian | 210 x 297 | Baseline monochrome A4 demo |
| [mondrian_12x12_paint](mondrian_12x12_paint.json) | mondrian | 304.8 x 304.8 | Legacy color/brush behavior; retained |
| [sketch_demo_a4](sketch_demo_a4.json) | sketch | 210 x 297 | Optional photo edge tracing |
| [image_to_mondrian_demo_a4](image_to_mondrian_demo_a4.json) | image_to_mondrian | 210 x 297 | Optional quantized fill |
| [image_to_mondrian_lenna_a4](image_to_mondrian_lenna_a4.json) | image_to_mondrian | 210 x 297 | Sample/tuning variant |
| [image_to_mondrian_minions_a4](image_to_mondrian_minions_a4.json) | image_to_mondrian | 210 x 297 | Sample variant |
| [gemini_mondrian_demo_a4](gemini_mondrian_demo_a4.json) | gemini_mondrian | 210 x 297 | Optional paid API restyling |
| [gemini_mondrian_lenna_a4](gemini_mondrian_lenna_a4.json) | gemini_mondrian | 210 x 297 | API sample variant |
| [gemini_mondrian_man_a4](gemini_mondrian_man_a4.json) | gemini_mondrian | 210 x 297 | API sample variant |
| [line_art_demo_a4](line_art_demo_a4.json) | line_art | 210 x 297 | Clean line art |
| [line_art_ai_a4](line_art_ai_a4.json) | line_art | 297 x 210 | Landscape clean line art |

Route-specific schema details stay in [the route READMEs](../Image_Process/README.md).
There is no committed generator config for the ad hoc 4k paths in
`output/experiments/`. A 4k robot profile is not a substitute for one.
