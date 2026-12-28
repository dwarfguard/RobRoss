# Project map

[Home](../README.md) · [Setup](guides/getting-started.md) · [Documentation](README.md)

## Follow a drawing through the code

| Stage | Where to look | What changes here |
| --- | --- | --- |
| Select input | [Profiles](../configs/README.md) · [Sample images](../Image_Process/assets/) | Image, paper size, margins and pen width |
| Generate paths | [Artwork routes](../Image_Process/README.md) · [CLI](../tools/robross.py) | Artwork becomes strokes in paper coordinates |
| Validate | [Command contract](reference/painting-paths-format.md) · [Validator](../Image_Process/mondrian/path_validation.py) | Canvas boundaries and pen-state transitions |
| Inspect | [Outputs](../output/README.md) · [Gallery](../generate_output_gallery.py) · [Web panel](../webapp/README.md) | Previews, command files and run statistics |
| Execute | [ROS package](../ros2/README.md) · [Motion translation](reference/motion-translation.md) | A calibrated frame maps millimeters to robot poses |

## Physical components

| Location | Purpose |
| --- | --- |
| [CAD](../CAD/README.md) | Mechanical assemblies and print exports. Preserve assembly references. |
| [Firmware](../firmware/README.md) | ESP32 gripper and bench diagnostics |
| [Eye-in-hand](../eye_in_hand/README_EN.md) | Optional arm-mounted camera for teaching a canvas |
| [Legacy calibration](../handeye_calibration/README.md) | Compatibility redirect for the retired fixed-camera launcher |
| [Deployment](../deployment/README.md) | Clock synchronization and realtime host policy |
| [Hardware stack](../start_hardware_stack.sh) · [Painting launcher](../start_painting.sh) | Physical session entry points. Read [status](STATUS.md) first. |

## Development

- [Dependencies](../requirements/README.md) are grouped by task.
- [Tools](../tools/README.md) run each artwork route in its own process. Several routes use the same module names. [The manifest](../tools/project_manifest.json) records shared helper copies and test locations.
- [Integration tests](../tests/README.md) exercise the CLI and web panel. Algorithm tests live beside each route. [GitHub Actions](../.github/workflows/software.yml) runs software checks on Windows and Ubuntu.
- [Maintenance records](maintenance/README.md) cover decisions, branches and previous file locations.
