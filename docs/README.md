# RobRoss documentation

[Run the offline demo](guides/getting-started.md) · [Find a file](PROJECT_MAP.md) · [Check hardware readiness](STATUS.md)

## Drawing software

| Task | Guide |
| --- | --- |
| Set up Python and run your first drawing | [Getting started](guides/getting-started.md) · [Troubleshooting](guides/getting-started.md#troubleshooting) |
| Choose a method and canvas | [Artwork routes](../Image_Process/README.md) · [Profiles](../configs/README.md) |
| Use the browser interface or inspect saved runs | [Local panel](../webapp/README.md) · [Outputs](../output/README.md) |
| Read or implement commands | [Path JSON format](reference/painting-paths-format.md) · [Motion translation](reference/motion-translation.md) |
| Change and test code | [Contributing](../CONTRIBUTING.md) · [Command reference](../tools/README.md) · [Dependencies](../requirements/README.md) |

## Robot and workspace

Start with [simulation](guides/setup-ros2.md) and the [ROS package](../ros2/README.md).
For a physical session, read [current status](STATUS.md) and resolve the
controller prerequisites before following the [hardware guide](guides/hardware-run.md).

- [Profiles and parameters](../ros2/robross_painter/REFERENCE.md)
- [Camera calibration records](../eye_in_hand/CALIBRATION_RECORDS.md) and [workflow after calibration](guides/painting-after-calibration.md)
- [Mechanical designs](../CAD/README.md), [gripper firmware](../firmware/README.md) and [host configuration](../deployment/README.md)

## Design and evidence

- [A4 prototype requirements](requirements/prototype-v1.md)
- [Hardware reports](history/README.md) and [experimental procedures](experiments/README.md)
- [Hardware remediation](plans/hardware-remediation.md) and [proposed force control](plans/force-control.md)
- [Repository maintenance, migration notes and open decisions](maintenance/README.md)
