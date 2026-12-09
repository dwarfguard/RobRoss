# RobRoss Agent Guidance

Read `README.md`, `docs/STATUS.md`, `docs/PROJECT_MAP.md`, and `CLAUDE.md` before
making changes. Use `CONTRIBUTING.md` for repository workflow and verification.

- Current baseline: A4 monochrome pen demo; treat optional routes and force
  control plans separately from physical qualification.
- Preserve route subprocess isolation and documented duplicate-helper semantics.
- Do not alter motion geometry, guards, clock policy or hardware evidence to
  make a check pass. Hardware templates default to dry-run.
- Do not infer calibration validity or hardware approval from committed samples.
- Keep CAD assembly dependencies and camera default paths intact unless a
  reviewed migration updates all consumers.
- Use `python tools/robross.py check` and isolated suite runs; report ROS/hardware
  checks that cannot be performed instead of presenting them as passed.
- Record unresolved owner decisions in `docs/OWNER_REVIEW.md`.
