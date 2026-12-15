# RobRoss · Robot drawing from image to motion

RobRoss explores how a robot can draw reliably on real paper. The challenge
is to preserve the artist's lines as the pen lifts, changes direction and
returns to a surface that may be slightly tilted or uneven.

A Python planner orders strokes in millimeters. A separate ROS 2 Humble
and MoveIt executor maps them
onto a taught canvas for an Aubo i5. You can generate, inspect and benchmark
the paths on a laptop with **Python 3.10+**. The A4 demo needs no robot, API key
or third-party package.

| Procedural lines | Sketch from a photo | Color regions |
| --- | --- | --- |
| ![A4 drawing with dashed pen-up travel](output/demo_v1_a4_pen/path_preview.svg) | ![Apple edges traced as pen strokes](output/sketch_demo_a4/sketch_path_preview.svg) | ![Quantized regions drawn as fills](output/image_to_mondrian_demo_a4/image_to_mondrian_path_preview.svg) |

These are software previews. The physical baseline is a monochrome pen on A4.
A [July session](docs/history/2026-07-31-hardware-status.md) recorded a supervised
drawing. [August tests](docs/history/2026-08-11-12-root-cause-findings.md)
exposed stale robot feedback and clock jumps. The current build still needs
[physical qualification](docs/STATUS.md).

## Run the offline demo

From the repository root, run

```bash
python tools/robross.py generate --profile demo_v1_a4_pen --seed 123
python Image_Process/mondrian/benchmark.py
python tools/robross.py test --suite mondrian
```

Open `output/local_demo_v1_a4_pen/path_preview.svg`. Solid lines show strokes
and dashed lines show travel with the pen raised. Seed 123 produces **22 commands
and five continuous paths**. Compare the [reference JSON](output/demo_v1_a4_pen/painting_paths.json)
with the [animated sequence](output/demo_v1_a4_pen/path_animation.svg).
The CLI prints the file hash. For a second run, add `--output-dir output/local_second`
to the generation command. Failed runs move to `output/local_failed/` for diagnosis.

## How much travel does ordering save?

Across 100 A4 layouts, the [planner](Image_Process/mondrian/path_optimizer.py)
reduced mean pen-up XY travel from **2,129.76 mm to 544.65 mm** compared with
drawing lines as generated. It joins neighboring endpoints, then picks the
nearest end of the next path. Four of 1,131 segments shifted at a join, by
at most 0.36 mm. The **74.4% reduction** measures geometric distance only.
[Reproduce the benchmark and inspect its limits](Image_Process/mondrian/README.md#travel-benchmark).

## Inspect the engineering

- [Path format](docs/reference/painting-paths-format.md) and [validation](Image_Process/mondrian/path_validation.py) separate drawing geometry from robot calibration.
- [Motion translation](docs/reference/motion-translation.md) explains how paper coordinates become robot poses. [Executor checks](ros2/robross_painter/src/executor_safety.cpp) and [their tests](ros2/robross_painter/test/test_executor_safety.cpp) cover the motion boundary.
- [Six recorded failures](docs/history/2026-08-11-12-root-cause-findings.md) show why a recent message timestamp alone cannot establish fresh joint feedback. [The remediation plan](docs/plans/hardware-remediation.md) tracks the response.

## Try the image routes and local panel

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements/dev.txt
python tools/robross.py profiles
python tools/robross.py generate --profile sketch_demo_a4
python tools/robross.py check --validate-paths
python tools/robross.py test
python webapp/app.py
```

The repository check requires a Git checkout. Open [the local panel](http://127.0.0.1:5050). Gemini API access and optional
face protection require separate dependencies; see [requirements](requirements/README.md).
Software tests and previews do not move the arm.

## Project and contributors

Bryan leads the robotics software and system integration work. His contributions
include the [ROS 2 drawing executor](https://github.com/dwarfguard/RobRoss/commit/e82a8fefc6011748f77b4883ebe0bd8bd25937c9),
[continuous drawing and travel planning](https://github.com/dwarfguard/RobRoss/commit/1afa483f06e5b7981821ded4b3314a00267fbc22),
[endpoint settling checks](https://github.com/dwarfguard/RobRoss/commit/6b8b8bcbaa7e1c3eb94667ff05bc46479cbe16bf)
and [hardware diagnostics](https://github.com/dwarfguard/RobRoss/commit/34543b24de2090183af8f6035b16b57212e19ddb).

Collaborators designed the [mechanical parts](CAD/README.md). The project also
includes contributions to image processing, the web panel, gripper firmware
and eye-in-hand calibration. See the [commit history](https://github.com/dwarfguard/RobRoss/commits/sai/)
for individual changes.

## Find the right entry point

| Goal | Entry point |
| --- | --- |
| Understand the layout and component maturity | [Project map](docs/PROJECT_MAP.md) |
| Read documentation by purpose | [Documentation index](docs/README.md) |
| Review decisions requiring the owner | [Owner review](docs/OWNER_REVIEW.md) |
| Review this cleanup and validation | [Organization review](docs/ORGANIZATION_REVIEW.md) |
| Generate artwork using any of five routes | [Artwork routes](Image_Process/README.md) |
| Choose an artwork or robot profile | [Artwork configs](configs/README.md) / [robot configs](ros2/robross_painter/config/README.md) |
| Build the ROS workspace and use fake hardware | [Workspace setup](docs/guides/setup-ros2.md) / [painter guide](ros2/robross_painter/README.md) |
| Prepare a supervised hardware session | [Current qualification status](docs/STATUS.md) then [hardware procedure](docs/guides/hardware-run.md) |
| Use the arm-mounted camera | [Eye-in-hand](eye_in_hand/README_EN.md) and [calibration provenance](eye_in_hand/CALIBRATION_RECORDS.md) |
| Find CAD, firmware, or deployment files | [CAD](CAD/README.md) / [firmware](firmware/README.md) / [deployment](deployment/README.md) |
| Find generated reference or experimental paths | [Output index](output/README.md) |
| Review unmerged work on other branches | [Branch inventory](docs/BRANCHES.md) |

## Working conventions

Artwork configs describe paper-space geometry: millimeters, top-left origin,
x right, y down. Robot calibration and motion limits belong in the ROS package.
The [path format](docs/reference/painting-paths-format.md) separates generation
from execution. Route folders remain independent; their similarly named modules
must run in separate processes. See [contributor guidance](CONTRIBUTING.md)
and [agent guidance](AGENTS.md).

Real hardware requires a reviewed local profile, freshly taught canvas, the
`start_hardware_stack.sh` clock gate, qualification evidence, and a supervising
operator. Checked-in hardware profiles now default to `dry_run: true`.
