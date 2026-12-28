# RobRoss

RobRoss turns images or generated designs into **robot drawing paths** in millimeters. A ROS 2 and MoveIt executor maps those paths onto
paper for an Aubo i5 arm.

[Get started](docs/guides/getting-started.md) · [Artwork routes](Image_Process/README.md) · [Robot setup](ros2/README.md) · [Project map](docs/PROJECT_MAP.md) · [All docs](docs/README.md)

| Generated lines | Photo outlines | Color fills |
| :---: | :---: | :---: |
| [![A4 lines and pen-up travel](output/demo_v1_a4_pen/path_preview.svg)](Image_Process/mondrian/README.md) | [![Apple traced from a photo](output/sketch_demo_a4/sketch_path_preview.svg)](Image_Process/sketch/README.md) | [![Quantized regions filled with pen strokes](output/image_to_mondrian_demo_a4/image_to_mondrian_path_preview.svg)](Image_Process/image_to_mondrian/README.md) |

## Run the demo

With **Python 3.10+**, run this from the repository root. The demo uses the
standard library and works offline without a robot or API key.

```sh
python tools/robross.py demo --open
```

Use `python3` on macOS or Linux if needed. A browser opens a local animation.
The demo compares **22 commands and 5 continuous paths** with the
[reference drawing](output/demo_v1_a4_pen/painting_paths.json).
Each run gets its own folder. Omit `--open` on a headless machine.

**Need a checkout?** [Download and setup instructions for Windows, macOS and Linux](docs/guides/getting-started.md).

## Choose a workflow

| I want to… | Start here |
| --- | --- |
| Draw from a photo or illustration | [Image setup and local panel](docs/guides/getting-started.md#images-and-local-panel) · [Choose a profile](configs/README.md) |
| Inspect generated files | [Outputs and gallery](output/README.md) · [Command format](docs/reference/painting-paths-format.md) |
| Understand the planner | [Stroke ordering](Image_Process/mondrian/path_optimizer.py) · [Sketch tracing](Image_Process/sketch/README.md#tracing-performance) |
| Simulate arm motion | [ROS 2 workspace](docs/guides/setup-ros2.md) · [RViz walkthrough](ros2/robross_painter/README.md#run-in-rviz) |
| Develop and test | [Contributing](CONTRIBUTING.md) · [CLI and tests](tools/README.md) |

## How it works

1. An [artwork route](Image_Process/README.md) generates lines, traces edges or fills regions.
2. The planner joins and orders strokes. The [validator](Image_Process/mondrian/path_validation.py) checks canvas bounds and pen state.
3. The [robot executor](docs/reference/motion-translation.md) converts paper coordinates into tool poses using a taught canvas.

Across 100 A4 layouts, ordering reduced mean pen-up distance from 2,130 to
545 mm (**74.4%**). Four of 1,131 segments shifted by up to 0.36 mm at joins.
[Benchmark method and limits](Image_Process/mondrian/README.md#travel-benchmark)

> [!IMPORTANT]
> The previews above show software output. The current robot build still needs
> [physical qualification](docs/STATUS.md) after [feedback and timing failures](docs/history/2026-08-11-12-root-cause-findings.md).
> Hardware profiles default to dry-run. Review the [hardware procedure](docs/guides/hardware-run.md) before any physical session.
