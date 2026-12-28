# Robot software

[Home](../README.md) · [Hardware status](../docs/STATUS.md) · [Offline drawing demo](../docs/guides/getting-started.md)

The [painter package](robross_painter/README.md) reads drawing commands in
millimeters and turns them into pen-tip poses for MoveIt.

## Simulate first

1. Prepare Ubuntu 22.04 and ROS 2 Humble using the [workspace guide](../docs/guides/setup-ros2.md).
2. Build and test the selected packages. The [driver manifest](robross_aubo.repos) pins the Aubo driver.
3. Follow [Run in RViz](robross_painter/README.md#run-in-rviz) with fake hardware.

## Understand the executor

| Component | Reference |
| --- | --- |
| Input commands | [Path format](../docs/reference/painting-paths-format.md) |
| Pose generation | [Motion translation](../docs/reference/motion-translation.md) · [Executor source](robross_painter/src/painting_executor.cpp) |
| Limits and checks | [Profiles](robross_painter/config/README.md) · [Parameters](robross_painter/REFERENCE.md) · [Tests](robross_painter/test/) |

## Physical sessions

The manifest does not pin the required source controller overlay. Resolve the
[build prerequisites](../docs/guides/setup-ros2.md#physical-build-is-pending-controller-selection)
and review [qualification status](../docs/STATUS.md) before following the
[supervised procedure](../docs/guides/hardware-run.md). Simulation and software
tests alone cannot establish hardware readiness.
