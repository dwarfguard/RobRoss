# Get started with RobRoss

[Home](../../README.md) · [All guides](../README.md) · [Command reference](../../tools/README.md)

The drawing demo and image tools run on a laptop. No robot connection is required.

| Goal | Requirements | Next step |
| --- | --- | --- |
| Watch the pen draw | Python 3.10+ | [Offline demo](#offline-demo) |
| Process a photo or line drawing | Python, pip and a virtual environment | [Images and local panel](#images-and-local-panel) |
| Run all software tests | Git checkout and development dependencies | [Development](#development) |
| Simulate a robot | Ubuntu 22.04 and ROS 2 Humble | [ROS setup](setup-ros2.md) |

## Get the code

If you already see `tools/robross.py` in your checkout, open a terminal in
the folder containing `README.md` and `tools/` and skip to the demo.

This guide follows the development branch in [PR #43](https://github.com/dwarfguard/RobRoss/pull/43).
The default branch has a different layout. Choose one method.

- **ZIP** — On [the development branch](https://github.com/dwarfguard/RobRoss/tree/codex/organize-project-2026-12-09), select **Code → Download ZIP**. Extract it and open a terminal inside the extracted project folder.
- **Git** — In a directory where you want to create a new `RobRoss` folder, run

```sh
git clone --depth 1 --branch codex/organize-project-2026-12-09 https://github.com/dwarfguard/RobRoss.git
cd RobRoss
```

## Offline demo

**Windows PowerShell**

```powershell
py -3 --version
py -3 tools/robross.py demo --open
```

**macOS or Linux**

```bash
python3 --version
python3 tools/robross.py demo --open
```

Use Python 3.10 or newer. If the Windows launcher is missing, substitute `python`
for `py -3` after checking `python --version`.

Look for `A4 demo passed: 22 commands, 5 continuous paths.` The browser plays
a roughly 35-second sequence. Reload to replay. Without a browser, omit `--open`.
The CLI prints the location of the new `output/local_preview_…/` folder.

| File in the run folder | What to inspect |
| --- | --- |
| `path_animation.svg` | Drawing order over time |
| `path_preview.svg` | Solid ink lines and dashed pen-up travel |
| `painting_paths.json` | Commands, canvas dimensions and validation |
| `_config.json` | Effective generation settings |

## Images and local panel

These commands create an isolated environment and run the bundled apple example.
They call the environment's Python directly, so shell activation is optional.
The first install needs internet access. For **CLI only**, replace `web.txt`
with `images.txt` and skip the last command.

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements/web.txt
.\.venv\Scripts\python.exe tools/robross.py generate --profile sketch_demo_a4
.\.venv\Scripts\python.exe webapp/app.py
```

**macOS or Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements/web.txt
.venv/bin/python tools/robross.py generate --profile sketch_demo_a4
.venv/bin/python webapp/app.py
```

Open [the local panel](http://127.0.0.1:5050). Find `local_sketch_demo_a4`
or select a route, choose an image and click **Process**. Stop the server with
**Ctrl+C**. The panel stores uploads locally under `output/upload_*/`.
Gemini is optional, sends images to a paid service and requires separate
[installation and consent](../../requirements/README.md).

For a clean illustration choose [line art](../../Image_Process/line_art/README.md).
For photographs choose [sketch](../../Image_Process/sketch/README.md).
See [all five routes](../../Image_Process/README.md) for sample profiles.

## Development

Use a Git checkout. From the root, use the virtual environment created above.

**Windows PowerShell**

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements/dev.txt
.\.venv\Scripts\python.exe tools/robross.py check --validate-paths
.\.venv\Scripts\python.exe tools/robross.py test
```

**macOS or Linux**

```bash
.venv/bin/python -m pip install -r requirements/dev.txt
.venv/bin/python tools/robross.py check --validate-paths
.venv/bin/python tools/robross.py test
```

The software suite runs each route separately. ROS and hardware checks have
their own [workspace and prerequisites](../../ros2/README.md).

## Troubleshooting

| Symptom | Fix |
| --- | --- |
| Cannot open `tools/robross.py` | Check the branch and open a terminal in the extracted project root. |
| Missing `cv2`, `skimage` or `flask` | Use the same virtual environment interpreter to install dependencies and run the command. |
| Output directory exists | Add `--output-dir output/local_second` to `generate` or choose another unused `local_` name. The `demo` command always uses a fresh folder. |
| No browser opened | Open the printed file URL manually. The static preview works without a server. |
| Repository check reports a Git error | Use the Git clone above. ZIP downloads can still run the demo and generate artwork. |
