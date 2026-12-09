# RobRoss / R.O.B Ross

RobRoss converts prepared artwork into millimeter drawing paths and executes
them with an Aubo i5 through ROS 2 Humble and MoveIt. The documented Demo v1
baseline is monochrome pen drawing on A4 paper. Other image routes, larger
canvases, color profiles, and camera-assisted teaching are optional extensions.

**Start with [project status](docs/STATUS.md).** `sai` is the base for this
organization work, not a verified release: it contains newer hardware controls
than `main`, but other branches contain unmerged work. The last dated hardware
investigation records failures on August 11-12, 2026; this cleanup does not
establish that the subsequent source has passed physical qualification.

## Software quick start

Run commands from the repository root. The procedural Mondrian route needs
only Python's standard library:

```bash
python tools/robross.py profiles
python tools/robross.py generate --profile demo_v1_a4_pen --seed 123
python tools/robross.py check
python tools/robross.py test --suite mondrian
```

The generation command writes a local run to `output/local_demo_v1_a4_pen/`,
including the exact `_config.json` used. It does not overwrite the committed
reference samples. Open `path_preview.svg` there, or run
`python generate_output_gallery.py` and open `output/index.html`.
Direct route CLIs remain supported; pass the same config to both Mondrian steps.

For image routes and the optional local web panel:

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements/dev.txt
python tools/robross.py test
python webapp/app.py
```

Open [the local panel](http://127.0.0.1:5050). Gemini API access and optional
face protection require separate dependencies; see [requirements](requirements/README.md).
Software tests and previews do not move the arm.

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
