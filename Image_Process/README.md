# Choose an artwork route

[Setup](../docs/guides/getting-started.md) · [All profiles](../configs/README.md) · [Output files](../output/README.md)

| Input | Method | Example profile |
| --- | --- | --- |
| No image | [Mondrian](mondrian/README.md) generates a geometric design. The default needs only Python. | [demo_v1_a4_pen](../configs/demo_v1_a4_pen.json) |
| Photograph | [Sketch](sketch/README.md) detects edges and traces outlines. | [sketch_demo_a4](../configs/sketch_demo_a4.json) |
| Clean illustration | [Line art](line_art/README.md) traces the center of each line to avoid double outlines. | [line_art_demo_a4](../configs/line_art_demo_a4.json) |
| Photograph with color | [Color fill](image_to_mondrian/README.md) groups regions into a five-color palette and draws their borders. | [image_to_mondrian_demo_a4](../configs/image_to_mondrian_demo_a4.json) |
| Photograph for external restyling | [Gemini](gemini_mondrian/README.md) sends the image to a paid API before local vectorization. | [gemini_mondrian_demo_a4](../configs/gemini_mondrian_demo_a4.json) |

## Try your own image

Install the [image dependencies](../requirements/README.md), then run from the
repository root with your environment's Python. Replace the example file with
your own path. Quote filenames containing spaces.

```sh
python tools/robross.py generate --profile sketch_demo_a4 --source Image_Process/assets/apple.png --output-dir output/local_apple
python generate_output_gallery.py
```

Open `output/index.html` in your browser. Choose a new `output/local_<name>`
for each run. Omit `--source` to use the sample in the profile.
The CLI requires `--allow-api` for Gemini. The other four routes run locally.

## Adding a route

Keep each algorithm in its own folder. Register its scripts and tests in the
[manifest](../tools/project_manifest.json) and update the [web adapter](../webapp/route_adapters.py).
Run routes in separate processes because their local modules share names.
See the [command format](../docs/reference/painting-paths-format.md) for the
interface to the robot executor.
