# Contributing

Start with [development setup](docs/guides/getting-started.md#development) and the
[project map](docs/PROJECT_MAP.md). See [current status](docs/STATUS.md) for
hardware limits and [implementation notes](CLAUDE.md) for route isolation.

## Make a change

1. Branch from the reviewed development base (`sai` for this cleanup).
2. Keep artwork geometry, validation and robot execution separate. Avoid moving
   runtime/CAD/calibration paths without checking consumers and recording a migration.
3. Use local generated outputs (`python tools/robross.py generate ...`) instead
   of replacing committed samples during ordinary development.
4. Run `python tools/robross.py check` and the relevant isolated test suite.
   Install `requirements/dev.txt` for image tests; full ROS checks require the
   Ubuntu 22.04/Humble workspace documented in [setup](docs/guides/setup-ros2.md).
5. Update living module docs. Put dated measurements in `docs/history/`, pending
   work in `docs/plans/`, and machine-specific experiments in `docs/experiments/`.
6. Submit a pull request with behavioral effects, verification and limits.

Each image route imports same-named local modules. Test routes in separate
processes; do not run all route test directories in one interpreter.
Shared geometry implementations remain intentionally copied; the repository
checker detects implementation drift while allowing file-header differences.

Hardware changes need separate build, simulation and supervised hardware
qualification. Preserve host timing gates and all safety guards. Record exact
RobRoss/driver/controller/model identities and session-local inputs.

Do not include API keys, local environment files, build directories, ROS bags,
uploaded photos or machine-local calibration updates in ordinary source commits.
The current root licensing policy needs owner confirmation before redistribution.
